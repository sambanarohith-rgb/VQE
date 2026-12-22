"""H2 VQE benchmark using Qiskit 1.x and Qiskit Nature 0.7.

The script compares UCCSD and a hardware-efficient ansatz with COBYLA/SPSA.
It reports electronic-plus-nuclear total energies against exact diagonalization.
Gradient variance is estimated by central finite differences; it is a diagnostic,
not by itself evidence of a barren plateau.
"""
from __future__ import annotations

from pathlib import Path
import numpy as np

from qiskit.circuit.library import TwoLocal
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp
from qiskit_algorithms import NumPyMinimumEigensolver, VQE
from qiskit_algorithms.optimizers import COBYLA, SPSA
from qiskit_nature.second_q.circuit.library import HartreeFock, UCCSD
from qiskit_nature.second_q.drivers import PySCFDriver
from qiskit_nature.second_q.mappers import JordanWignerMapper

BOND_LENGTH_ANGSTROM = 0.735
BASIS = "sto3g"
DEFAULT_SEED = 42
RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"


def build_h2_problem(bond_length: float = BOND_LENGTH_ANGSTROM):
    """Build the H2 electronic-structure problem with the PySCF driver."""
    if bond_length <= 0:
        raise ValueError("bond_length must be positive")
    driver = PySCFDriver(
        atom=f"H 0 0 0; H 0 0 {bond_length}",
        basis=BASIS,
        charge=0,
        spin=0,
    )
    return driver.run()


def build_ansatzes(problem, mapper):
    """Return UCCSD and hardware-efficient circuits on the same HF reference."""
    hf_state = HartreeFock(
        problem.num_spatial_orbitals,
        problem.num_particles,
        mapper,
    )
    uccsd = UCCSD(
        num_spatial_orbitals=problem.num_spatial_orbitals,
        num_particles=problem.num_particles,
        qubit_mapper=mapper,
        initial_state=hf_state,
    )
    hardware_efficient = TwoLocal(
        num_qubits=hf_state.num_qubits,
        rotation_blocks=["ry", "rz"],
        entanglement_blocks="cx",
        reps=2,
        initial_state=hf_state,
    )
    return {"UCCSD": uccsd, "Hardware-Efficient": hardware_efficient}


def _expectation(estimator, ansatz, operator, parameters) -> float:
    values = np.asarray(parameters, dtype=float).reshape(1, -1)
    pub_result = estimator.run([(ansatz, operator, values)]).result()[0]
    return float(np.asarray(pub_result.data.evs).reshape(-1)[0])


def finite_difference_gradient_variance(
    estimator,
    ansatz,
    operator,
    n_samples: int = 30,
    seed: int = DEFAULT_SEED,
    epsilon: float = 1e-5,
) -> float:
    """Estimate variance of the first-parameter gradient by central differences.

    This general numerical diagnostic avoids assuming the two-term parameter-
    shift identity applies to every generator in both ansatz families.
    """
    if ansatz.num_parameters == 0:
        raise ValueError("The ansatz must contain at least one parameter")
    if n_samples < 2 or epsilon <= 0:
        raise ValueError("n_samples must be >= 2 and epsilon must be positive")

    rng = np.random.default_rng(seed)
    gradients = []
    for _ in range(n_samples):
        theta = rng.uniform(-np.pi, np.pi, size=ansatz.num_parameters)
        plus, minus = theta.copy(), theta.copy()
        plus[0] += epsilon
        minus[0] -= epsilon
        e_plus = _expectation(estimator, ansatz, operator, plus)
        e_minus = _expectation(estimator, ansatz, operator, minus)
        gradients.append((e_plus - e_minus) / (2.0 * epsilon))
    return float(np.var(gradients, ddof=1))


def run_vqe_benchmark(
    seed: int = DEFAULT_SEED,
    maxiter: int = 200,
    gradient_samples: int = 30,
):
    """Run the exact reference and the four ansatz/optimizer combinations."""
    if maxiter < 1:
        raise ValueError("maxiter must be positive")

    problem = build_h2_problem()
    mapper = JordanWignerMapper()
    electronic_hamiltonian = mapper.map(problem.hamiltonian.second_q_op())
    nuclear_repulsion = float(problem.nuclear_repulsion_energy)

    exact_result = NumPyMinimumEigensolver().compute_minimum_eigenvalue(
        electronic_hamiltonian
    )
    exact_total_energy = float(exact_result.eigenvalue.real) + nuclear_repulsion

    estimator = StatevectorEstimator()
    ansatzes = build_ansatzes(problem, mapper)
    optimizer_factories = {
        "COBYLA": lambda: COBYLA(maxiter=maxiter),
        "SPSA": lambda: SPSA(maxiter=maxiter),
    }
    rng = np.random.default_rng(seed)
    rows = []

    for ansatz_name, ansatz in ansatzes.items():
        gradient_variance = finite_difference_gradient_variance(
            estimator,
            ansatz,
            electronic_hamiltonian,
            n_samples=gradient_samples,
            seed=seed,
        )
        for optimizer_name, optimizer_factory in optimizer_factories.items():
            initial_point = rng.uniform(
                -0.1, 0.1, size=ansatz.num_parameters
            )
            algorithm = VQE(
                estimator=estimator,
                ansatz=ansatz,
                optimizer=optimizer_factory(),
                initial_point=initial_point,
            )
            result = algorithm.compute_minimum_eigenvalue(electronic_hamiltonian)
            total_energy = float(result.eigenvalue.real) + nuclear_repulsion
            rows.append(
                {
                    "ansatz": ansatz_name,
                    "optimizer": optimizer_name,
                    "energy_ha": total_energy,
                    "error_ha": abs(total_energy - exact_total_energy),
                    "evaluations": int(result.cost_function_evals),
                    "gradient_variance_fd": gradient_variance,
                    "gradient_method": "central finite difference",
                }
            )

    return exact_total_energy, rows


def main():
    exact_energy, rows = run_vqe_benchmark()
    print(f"Exact diagonalization reference: {exact_energy:.8f} Ha")
    for row in rows:
        print(
            f"{row['ansatz']:20s} | {row['optimizer']:6s} | "
            f"E={row['energy_ha']:.8f} Ha | "
            f"error={row['error_ha']:.3e} Ha | "
            f"evals={row['evaluations']:4d} | "
            f"grad_var_fd={row['gradient_variance_fd']:.3e}"
        )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    output = RESULTS_DIR / "benchmark_results.csv"
    import csv

    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (RESULTS_DIR / "final_energy.txt").write_text(
        f"{exact_energy:.10f}\n", encoding="utf-8"
    )
    print(f"Saved benchmark table to {output}")


if __name__ == "__main__":
    main()

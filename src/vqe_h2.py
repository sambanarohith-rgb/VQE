"""Reproducible H2 VQE baseline using Qiskit's Estimator primitive.

Environment: the Qiskit 0.45.1 / Qiskit Nature 0.6.0 stack pinned in
requirements.txt. The reported molecular energy includes nuclear repulsion.
"""

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import qiskit
import qiskit_nature
from qiskit.algorithms import VQE
from qiskit.algorithms.optimizers import SLSQP
from qiskit.primitives import Estimator
from qiskit_nature.circuit.library import HartreeFock
from qiskit_nature.converters.second_quantization import QubitConverter
from qiskit_nature.drivers import Molecule, PySCFDriver, UnitsType
from qiskit_nature.mappers.second_quantization import JordanWignerMapper
from qiskit_nature.problems.second_quantization.electronic import (
    ElectronicStructureProblem,
)

from energy_validation import total_energy


BOND_LENGTH_ANGSTROM = 0.735
BASIS = "sto3g"
CHARGE = 0
MULTIPLICITY = 1


def build_problem(bond_length_angstrom=BOND_LENGTH_ANGSTROM, basis=BASIS):
    """Build the H2 electronic structure problem and mapped qubit Hamiltonian."""
    molecule = Molecule(
        geometry=[
            ["H", [0.0, 0.0, 0.0]],
            ["H", [0.0, 0.0, float(bond_length_angstrom)]],
        ],
        charge=CHARGE,
        multiplicity=MULTIPLICITY,
    )
    driver = PySCFDriver(
        molecule=molecule, basis=basis, unit=UnitsType.ANGSTROM
    )
    electronic_structure_problem = ElectronicStructureProblem(driver)
    electronic_hamiltonian = electronic_structure_problem.second_q_ops()[0]

    converter = QubitConverter(mapper=JordanWignerMapper())
    qubit_hamiltonian = converter.convert(
        electronic_hamiltonian,
        num_particles=electronic_structure_problem.num_particles,
    )
    return driver, electronic_structure_problem, converter, qubit_hamiltonian


def run_vqe(output_dir="results", maxiter=200, seed=7):
    """Run VQE, record every objective evaluation, and validate vs exact diagonalization."""
    np.random.seed(seed)
    driver, problem, converter, qubit_hamiltonian = build_problem()

    initial_state = HartreeFock(
        problem.num_spatial_orbitals,
        problem.num_particles,
        converter,
    )
    ansatz = __import__(
        "qiskit_nature.circuit.library", fromlist=["UCCSD"]
    ).UCCSD(
        qubit_converter=converter,
        num_particles=problem.num_particles,
        num_spatial_orbitals=problem.num_spatial_orbitals,
        initial_state=initial_state,
    )

    nuclear_repulsion = float(driver.run().nuclear_repulsion_energy)
    exact_electronic_energy = float(
        np.linalg.eigvalsh(qubit_hamiltonian.to_matrix()).min().real
    )
    exact_total_energy = total_energy(exact_electronic_energy, nuclear_repulsion)

    history = []

    def record_evaluation(eval_count, parameters, mean, metadata):
        history.append(
            {
                "evaluation": int(eval_count),
                "electronic_energy_hartree": float(np.real(mean)),
                "total_energy_hartree": total_energy(
                    float(np.real(mean)), nuclear_repulsion
                ),
                "standard_deviation": (
                    float(np.sqrt(max(float(metadata["variance"]), 0.0)))
                    if isinstance(metadata, dict)
                    and isinstance(metadata.get("variance"), (int, float))
                    else None
                ),
            }
        )

    optimizer = SLSQP(maxiter=maxiter)
    estimator = Estimator()
    algorithm = VQE(
        estimator=estimator,
        ansatz=ansatz,
        optimizer=optimizer,
        callback=record_evaluation,
    )
    result = algorithm.compute_minimum_eigenvalue(qubit_hamiltonian)
    vqe_total_energy = total_energy(float(np.real(result.eigenvalue)), nuclear_repulsion)

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    with (output_path / "convergence.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "evaluation",
                "electronic_energy_hartree",
                "total_energy_hartree",
                "standard_deviation",
            ],
        )
        writer.writeheader()
        writer.writerows(history)

    metadata = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "molecule": "H2",
        "bond_length_angstrom": BOND_LENGTH_ANGSTROM,
        "basis": BASIS,
        "mapping": "Jordan-Wigner",
        "ansatz": "UCCSD",
        "initial_state": "Hartree-Fock",
        "optimizer": "SLSQP",
        "optimizer_maxiter": maxiter,
        "seed": seed,
        "num_particles": list(problem.num_particles),
        "num_spatial_orbitals": int(problem.num_spatial_orbitals),
        "num_qubits": int(ansatz.num_qubits),
        "nuclear_repulsion_energy_hartree": nuclear_repulsion,
        "vqe_electronic_energy_hartree": float(np.real(result.eigenvalue)),
        "vqe_total_energy_hartree": vqe_total_energy,
        "exact_diagonalization_total_energy_hartree": exact_total_energy,
        "absolute_error_hartree": abs(vqe_total_energy - exact_total_energy),
        "optimizer_evaluations": len(history),
        "qiskit_version": qiskit.__version__,
        "qiskit_nature_version": qiskit_nature.__version__,
        "numpy_version": np.__version__,
    }
    (output_path / "run_metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    (output_path / "final_energy.txt").write_text(
        f"{vqe_total_energy:.12f}\n", encoding="utf-8"
    )

    print(f"VQE total energy: {vqe_total_energy:.12f} Ha")
    print(f"Exact total energy: {exact_total_energy:.12f} Ha")
    print(f"Absolute error: {metadata['absolute_error_hartree']:.3e} Ha")
    print(f"Evaluations: {len(history)}")
    return metadata


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the H2 VQE baseline.")
    parser.add_argument("--output-dir", default="results")
    parser.add_argument("--maxiter", type=int, default=200)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    run_vqe(output_dir=args.output_dir, maxiter=args.maxiter, seed=args.seed)

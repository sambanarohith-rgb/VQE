# H2 Variational Quantum Eigensolver baseline

A reproducible, simulator-based VQE baseline for the hydrogen molecule. The
repository is being rebuilt as a research starting point; the current benchmark
is deliberately narrow and should not be presented as evidence of quantum
advantage or hardware performance.

## Scientific setup

| Component | Setting |
|---|---|
| Molecule | H2, bond length 0.735 Å |
| Basis | STO-3G |
| Initial state | Hartree–Fock |
| Ansatz | UCCSD |
| Fermion-to-qubit mapping | Jordan–Wigner |
| Optimizer | SLSQP |
| Execution | Qiskit Estimator primitive (statevector simulator) |

The reported molecular total energy is the VQE electronic eigenvalue plus the
nuclear-repulsion energy. The run also computes the lowest eigenvalue of the
mapped qubit Hamiltonian by exact matrix diagonalization and records the
absolute difference. Exact diagonalization is a small-system validation
baseline, not a scalable quantum computation.

## Environment

The compatibility target is Python 3.10 with Qiskit 0.45.1 and Qiskit Nature
0.6.0. Use a clean virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt -r requirements-dev.txt
```

PySCF installation may require platform-specific system packages. If its
installation fails, resolve that environment issue before interpreting any
simulation result.

## Run

```bash
python src/vqe_h2.py --output-dir results --maxiter 200 --seed 7
```

The run writes:

- `results/final_energy.txt`: molecular total energy in Hartree.
- `results/convergence.csv`: objective-evaluation history.
- `results/run_metadata.json`: configuration, software versions, evaluation
  count, VQE energy, exact-diagonalization energy, and absolute error.

The callback trace records the energy at each objective evaluation. Optimizer
iteration count and objective-evaluation count are not interchangeable.

## Tests

```bash
pytest -q
```

The dependency-free unit tests cover energy bookkeeping. Runtime import tests
and the integration job require the pinned quantum-chemistry stack. Tests do
not replace numerical validation: inspect the exact-diagonalization error and
the saved run metadata for every reported experiment.

## Repository map

- `src/vqe_h2.py`: H2 problem construction, VQE execution, exact baseline,
  trace and metadata output.
- `src/ansatz_design.py`: UCCSD construction helper.
- `src/optimizer_comparison.py`: optimizer factory for later controlled
  benchmarking.
- `src/energy_validation.py`: dependency-free energy bookkeeping.
- `tests/`: unit and runtime smoke tests.
- `notebooks/`: exploratory walkthroughs; generated plots are not a
  substitute for rerunning the experiment.

## Research limitations and next experiments

This repository currently provides one molecule, one basis, one mapping, one
ansatz, and one optimizer as a baseline. A meaningful optimizer study must use
multiple initializations and report objective evaluations, wall-clock time,
final energy error, convergence failures, and variability. An ansatz study
should additionally report parameter count, circuit depth, and two-qubit gate
count. Noise and error-mitigation claims require separately specified noise
models and repeated statistical runs.

The next research question worth testing is whether problem and circuit
features can predict a useful optimizer/initialization strategy. Compare any
learned policy against fixed classical baselines using held-out molecular
instances; do not train and evaluate on the same Hamiltonians.

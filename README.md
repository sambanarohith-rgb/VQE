# VQE H2 Molecular Simulation

A reproducible Variational Quantum Eigensolver (VQE) study of the hydrogen molecule using Qiskit 1.x, Qiskit Nature 0.7, and PySCF.

## Overview

The workflow constructs the H2 electronic Hamiltonian in the STO-3G basis, maps it to qubits with Jordan-Wigner, and compares UCCSD and a hardware-efficient ansatz using COBYLA and SPSA. An exact diagonalization reference is calculated for energy-error reporting.

The script also reports a first-parameter gradient-variance diagnostic estimated by central finite differences. This is not, by itself, proof of a barren plateau; a scaling study across qubit counts, circuit depths, and parameter samples is needed for that conclusion.

All reported energies are computed when the code runs. The repository does not hard-code a claim that every ansatz/optimizer combination reaches a specified error threshold.

## Installation & Usage

Recommended environment: Python 3.10 or 3.11. PySCF installation support depends on the operating system and Python version; use a supported Linux, macOS, or WSL environment if native installation fails.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
# .venv\\Scripts\\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python -m src.vqe_h2
pytest -q
```

The main script writes `results/benchmark_results.csv` and `results/final_energy.txt`.

## Benchmark Results

The reference energy and four VQE runs (UCCSD/Hardware-Efficient × COBYLA/SPSA) are generated at runtime. Each run reports total energy in Hartree, absolute error against exact diagonalization, objective evaluations, and the finite-difference gradient-variance diagnostic.

For a defensible research comparison, preserve the environment versions and random seed, and report optimizer convergence, parameter counts, circuit depth, gate counts, and multiple independent seeds. The included gradient statistic is a diagnostic, not a complete barren-plateau scaling analysis.

## Repository Contents

- `src/vqe_h2.py` — molecular Hamiltonian, ansätze, exact reference, VQE runs, and result export.
- `src/ansatz_design.py` — reusable Hartree-Fock, UCCSD, and hardware-efficient ansatz builders.
- `src/optimizer_comparison.py` — SLSQP, COBYLA, and SPSA constructors.
- `notebooks/VQE_walkthrough.ipynb` — exploratory notebook.
- `report/VQE.docx` — project report.
- `results/` — illustrative previously saved outputs; rerun the script to regenerate benchmark results.

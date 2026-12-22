<!-- CI badge -->
[![CI](https://github.com/sambanarohith-rgb/VQE-quantum/actions/workflows/ci.yml/badge.svg)](https://github.com/sambanarohith-rgb/VQE-quantum/actions/workflows/ci.yml)

# VQE-H2-Simulation

A reproducible repository for the project **"A Retrospective on the Variational Quantum Eigensolver Simulation of the Hydrogen Molecule"**.

## Project summary
This repository contains code, a report, and supporting files used to compute the ground-state energy of the H₂ molecule using the Variational Quantum Eigensolver (VQE) algorithm with Qiskit.

- **Ansatz:** UCCSD with a Hartree–Fock initial state  
- **Qubit mapping:** Jordan–Wigner  
- **Optimizer:** SLSQP (configurable)  
- **Basis set:** STO-3G  
- **Reported result (from report):** `-1.13730604` Hartree

## Quick start
1. Create and activate a Python environment (recommended Python 3.9+).
2. Install dev dependencies for fast checks:
```bash
pip install -r requirements-dev.txt
```
3. (Optional) Install full dependencies:
```bash
pip install -r requirements.txt
```
4. Run tests:
```bash
pytest -q
```

## Files of interest
- `src/vqe_h2.py` — end-to-end script for building the molecular Hamiltonian, creating the UCCSD ansatz, running VQE, and saving the result.
- `src/ansatz_design.py` — helper functions to build and customize ansätze.
- `src/optimizer_comparison.py` — utility to compare classical optimizers.
- `report/VQE.docx` — project report included in this repository.
- `results/final_energy.txt` — numeric final energy.

## Reproducibility note

The reported energy is a value recorded in the project artifacts. Re-run the end-to-end script in a compatible, pinned Qiskit Nature environment before presenting it as an independently reproduced result.

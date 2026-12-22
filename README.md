<!-- CI badge -->
[![CI](https://github.com/sambanarohith-rgb/VQE-quantum/actions/workflows/ci.yml/badge.svg)](https://github.com/sambanarohith-rgb/VQE-quantum/actions/workflows/ci.yml)

# VQE-H2-Simulation

A research-code repository for the project **"A Retrospective on the Variational Quantum Eigensolver Simulation of the Hydrogen Molecule"**.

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
- `report/VQE.docx` — project report included with this repository.
- `results/final_energy.txt` — numeric final energy.

## Compatibility and reproducibility

This project uses the legacy Qiskit 0.45 / Qiskit Nature 0.6 API. Use the pinned `requirements.txt` in a clean Python environment; current Qiskit 1.x/2.x APIs are not supported by this implementation. The energy shown above is the value recorded in the report, not a claim that the current checkout has been independently rerun. Re-run the end-to-end workflow and preserve the environment and output before describing it as reproduced.


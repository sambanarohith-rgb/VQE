"""Factories for reproducible classical optimizers used by VQE."""

from typing import Dict


def get_optimizers(maxiter: int = 200) -> Dict[str, object]:
    """Return fresh optimizer instances; imports are lazy for lightweight tests."""
    if maxiter <= 0:
        raise ValueError("maxiter must be a positive integer.")

    from qiskit.algorithms.optimizers import COBYLA, SPSA, SLSQP

    return {
        "SLSQP": SLSQP(maxiter=maxiter),
        "COBYLA": COBYLA(maxiter=maxiter),
        "SPSA": SPSA(maxiter=maxiter),
    }

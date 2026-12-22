"""Optimizer factories for molecular VQE comparisons."""
from qiskit_algorithms.optimizers import COBYLA, SLSQP, SPSA


def get_optimizers(maxiter=200):
    if maxiter < 1:
        raise ValueError("maxiter must be positive")
    return {
        "SLSQP": SLSQP(maxiter=maxiter),
        "COBYLA": COBYLA(maxiter=maxiter),
        "SPSA": SPSA(maxiter=maxiter),
    }

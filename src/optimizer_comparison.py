"""optimizer_comparison.py

Small utility to compare several classical optimizers with VQE (SLSQP, COBYLA, SPSA).
"""

from qiskit.algorithms.optimizers import SLSQP, COBYLA, SPSA

def get_optimizers():
    return {
        'SLSQP': SLSQP(maxiter=200),
        'COBYLA': COBYLA(maxiter=500),
        'SPSA': SPSA(maxiteriter=200)
    }

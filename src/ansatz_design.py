"""Ansatz construction helpers for molecular VQE."""

from qiskit_nature.circuit.library import UCCSD


def build_uccsd(
    qubit_converter,
    num_particles,
    num_spatial_orbitals,
    initial_state=None,
):
    """Build a UCCSD ansatz using the same converter as the Hamiltonian."""
    return UCCSD(
        qubit_converter=qubit_converter,
        num_particles=num_particles,
        num_spatial_orbitals=num_spatial_orbitals,
        initial_state=initial_state,
    )

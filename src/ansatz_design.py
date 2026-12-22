"""Ansatz builders for the H2 molecular VQE benchmark."""
from qiskit.circuit.library import TwoLocal
from qiskit_nature.second_q.circuit.library import HartreeFock, UCCSD


def build_hartree_fock(problem, qubit_mapper):
    return HartreeFock(
        problem.num_spatial_orbitals,
        problem.num_particles,
        qubit_mapper,
    )


def build_uccsd(problem, qubit_mapper, initial_state=None):
    if initial_state is None:
        initial_state = build_hartree_fock(problem, qubit_mapper)
    return UCCSD(
        num_spatial_orbitals=problem.num_spatial_orbitals,
        num_particles=problem.num_particles,
        qubit_mapper=qubit_mapper,
        initial_state=initial_state,
    )


def build_hardware_efficient(problem, qubit_mapper, reps=2):
    if reps < 1:
        raise ValueError("reps must be at least 1")
    initial_state = build_hartree_fock(problem, qubit_mapper)
    return TwoLocal(
        num_qubits=initial_state.num_qubits,
        rotation_blocks=["ry", "rz"],
        entanglement_blocks="cx",
        reps=reps,
        initial_state=initial_state,
    )

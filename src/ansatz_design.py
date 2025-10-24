"""ansatz_design.py

Helper functions to build or customize ansätze for molecular VQE.
"""

from qiskit_nature.circuit.library import UCCSD, HartreeFock
from qiskit_nature.converters.second_quantization import QubitConverter

def build_uccsd(qubit_converter: QubitConverter, num_particles, num_spatial_orbitals, initial_state=None):
    return UCCSD(qubit_converter=qubit_converter,
                 num_particles=num_particles,
                 num_spatial_orbitals=num_spatial_orbitals,
                 initial_state=initial_state)

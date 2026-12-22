"""vqe_h2.py

End-to-end VQE script for H2 using Qiskit Nature.

This script is configured to run on simulators. Adjust backend and credentials to use real hardware.
"""

import numpy as np
from qiskit_nature.drivers import PySCFDriver, UnitsType, Molecule
from qiskit_nature.problems.second_quantization.electronic import ElectronicStructureProblem
from qiskit_nature.converters.second_quantization import QubitConverter
from qiskit_nature.mappers.second_quantization import JordanWignerMapper
from qiskit.algorithms import VQE
from qiskit.primitives import Estimator
from qiskit.algorithms.optimizers import SLSQP
from qiskit_nature.circuit.library import UCCSD, HartreeFock

# Configuration
bond_length = 0.735  # Angstrom
basis = 'sto3g'
charge = 0
multiplicity = 1
qubit_mapper = JordanWignerMapper()
optimizer = SLSQP(maxiter=200)

def build_molecule(bond_length_angstrom):
    mol = Molecule(geometry=[['H', [0.0, 0.0, 0.0]],
                              ['H', [0.0, 0.0, bond_length_angstrom]]],
                   charge=charge,
                   multiplicity=multiplicity)
    return mol

def run_vqe():
    mol = build_molecule(bond_length)
    driver = PySCFDriver(molecule=mol, basis=basis, unit=UnitsType.ANGSTROM)
    qmolecule = driver.run()
    problem = ElectronicStructureProblem(driver)
    second_q_ops = problem.second_q_ops()
    hamiltonian = second_q_ops[0]

    qubit_converter = QubitConverter(mapper=qubit_mapper)
    qubit_op = qubit_converter.convert(hamiltonian, num_particles=problem.num_particles)

    num_spin_orbitals = problem.num_spatial_orbitals * 2
    num_particles = problem.num_particles
    init_state = HartreeFock(num_spin_orbitals, num_particles, qubit_converter)

    ansatz = UCCSD(qubit_converter=qubit_converter,
                   num_particles=num_particles,
                   num_spatial_orbitals=problem.num_spatial_orbitals,
                   initial_state=init_state)

    estimator = Estimator()

    vqe = VQE(estimator=estimator, ansatz=ansatz, optimizer=optimizer)
    result = vqe.compute_minimum_eigenvalue(operator=qubit_op)
    energy = result.eigenvalue.real + qmolecule.nuclear_repulsion_energy
    print(f"VQE Energy: {energy}")
    with open('results/final_energy.txt', 'w') as f:
        f.write(str(energy) + '\n')

if __name__ == '__main__':
    run_vqe()

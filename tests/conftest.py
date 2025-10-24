import sys
from types import ModuleType

# List of heavy modules to mock for fast CI runs
mock_modules = [
    'qiskit',
    'qiskit.algorithms',
    'qiskit.primitives',
    'qiskit_nature',
    'qiskit_nature.drivers',
    'qiskit_nature.drivers.pyscf',
    'qiskit_nature.problems',
    'qiskit_nature.converters',
    'qiskit_nature.mappers',
    'qiskit_nature.circuit',
    'pyscf',
    'pyscf.lib',
    'pyscf.scf'
]

class DummyModule(ModuleType):
    def __getattr__(self, name):
        # Return a simple callable for classes/functions or a DummyModule for submodules
        dummy = DummyModule(name)
        return dummy

def _insert_mocks():
    for mod in mock_modules:
        if mod not in sys.modules:
            sys.modules[mod] = DummyModule(mod)

_insert_mocks()

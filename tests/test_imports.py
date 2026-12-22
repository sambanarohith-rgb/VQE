from src.ansatz_design import build_hardware_efficient, build_uccsd
from src.optimizer_comparison import get_optimizers
from src.vqe_h2 import build_h2_problem, build_ansatzes, run_vqe_benchmark


def test_real_modules_import():
    assert callable(build_h2_problem)
    assert callable(build_ansatzes)
    assert callable(run_vqe_benchmark)
    assert callable(build_uccsd)
    assert callable(build_hardware_efficient)


def test_optimizer_factories_construct():
    optimizers = get_optimizers(maxiter=5)
    assert set(optimizers) == {"SLSQP", "COBYLA", "SPSA"}

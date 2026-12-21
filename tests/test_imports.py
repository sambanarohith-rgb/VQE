"""Smoke tests for runtime modules (run in the full-dependency CI job)."""

import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"


@pytest.mark.parametrize(
    "module_name",
    ["vqe_h2", "ansatz_design", "optimizer_comparison"],
)
def test_runtime_module_imports(module_name):
    if importlib.util.find_spec("qiskit") is None:
        pytest.skip("Qiskit runtime dependencies are not installed.")
    import sys

    sys.path.insert(0, str(SRC))
    try:
        __import__(module_name)
    finally:
        sys.path.remove(str(SRC))

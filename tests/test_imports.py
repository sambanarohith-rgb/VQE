import sys
import importlib
from pathlib import Path

# Add src directory to sys.path for imports
project_root = Path(__file__).resolve().parents[1]
src_dir = project_root / 'src'
sys.path.insert(0, str(src_dir))

modules = [
    'vqe_h2',
    'ansatz_design',
    'optimizer_comparison'
]

def test_import_modules():
    for m in modules:
        try:
            importlib.import_module(m)
        except Exception as e:
            raise ImportError(f'Failed to import module {m}: {e}')

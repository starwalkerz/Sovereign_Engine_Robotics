import ast
import sys
from pathlib import Path

def test_runtime_imports_are_stdlib_or_local():
    root=Path(__file__).parents[1]/'src'/'sovereign_transformer'
    local={p.stem for p in root.rglob('*.py')} | {p.name for p in root.iterdir() if p.is_dir()} | {'sovereign_transformer'}
    for path in root.rglob('*.py'):
        tree=ast.parse(path.read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                names=[alias.name.split('.')[0] for alias in node.names]
            elif isinstance(node,ast.ImportFrom) and node.module:
                names=[node.module.split('.')[0]]
            else:
                continue
            assert all(name in sys.stdlib_module_names or name in local for name in names), (path,names)

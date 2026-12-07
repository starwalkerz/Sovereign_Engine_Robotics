"""AST-level guard for the one-way dependency boundary."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
UPSTREAM_ROOTS = (
    ROOT / "sovereign",
    ROOT / "sovereign_robotics",
    ROOT / "sovereign_reasoning",
    ROOT / "integrations" / "causality-engine",
    ROOT / "integrations" / "sovereign_transformer",
)
FORBIDDEN_UPSTREAM = {
    "sovereign", "sovereign_robotics", "sovereign_reasoning",
    "causality_engine", "sovereign_transformer",
}

def _imports(path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module.split(".")[0])
    return found

def test_stirpes_source_does_not_import_upstream_packages():
    package = ROOT / "integrations" / "stirpes" / "src" / "sovereign_stirpes"
    for path in package.rglob("*.py"):
        assert not (_imports(path) & FORBIDDEN_UPSTREAM), str(path)

def test_upstream_sources_do_not_import_stirpes():
    for source_root in UPSTREAM_ROOTS:
        if not source_root.exists():
            continue
        for path in source_root.rglob("*.py"):
            assert "sovereign_stirpes" not in _imports(path), str(path)

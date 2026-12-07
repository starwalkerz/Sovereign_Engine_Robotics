from pathlib import Path
import pytest
from sovereign_eros_psyche.contracts import ScopeMode
from sovereign_eros_psyche.scopes import resolve_scopes


def test_synthesis_needs_no_files():
    llm, transformer = resolve_scopes(ScopeMode.SYNTHESIS)
    assert llm.role == "llm"
    assert transformer.role == "transformer"


def test_independent_loads_skill_shaped_files():
    root = Path(__file__).parents[1] / "scopes"
    llm, transformer = resolve_scopes(ScopeMode.INDEPENDENT, root)
    assert llm.role == "llm"
    assert transformer.role == "transformer"


def test_independent_requires_both_scope_files():
    with pytest.raises(ValueError):
        resolve_scopes(ScopeMode.INDEPENDENT)

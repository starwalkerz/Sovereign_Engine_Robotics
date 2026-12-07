# Applying the Stirpes integration

The complete tested repository archive includes all required changes. If applying only this directory to an existing checkout:

1. Copy this directory to `integrations/stirpes/`.
2. Add `integrations/README.md` from the integration overlay.
3. In `integrations/causality-engine/src/causality_engine/__init__.py`, correct `from .horizons import HorizonDetector` to `from .horizon import HorizonDetector`. The source file in this repository is `horizon.py`.
4. Update the root `[tool.pytest.ini_options]` so the full test suite discovers `tests`, `sovereign_reasoning/tests`, `integrations/causality-engine/tests`, `integrations/sovereign_transformer/tests`, and `integrations/stirpes/tests`, and adds each corresponding `src` directory to pytest's `pythonpath`.

The full repository archive already contains these changes. No runtime dependency or upstream import of Stirpes is introduced.

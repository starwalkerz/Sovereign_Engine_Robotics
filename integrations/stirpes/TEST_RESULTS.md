# Stirpes integration verification

Verified against the uploaded `Sovereign_Engine_Robotics-main.zip` snapshot, with Stirpes added under `integrations/stirpes/`.

## Test result

```text
python -m pytest -q
333 passed
```

The root pytest configuration now discovers the root, reasoning, causality-engine, sovereign-transformer, and Stirpes test suites, and adds their local `src` directories to the test import path. This affects test discovery only; it does not add runtime dependencies or package Stirpes into the root wheel.

## Additional checks

- `python -m compileall -q integrations/stirpes/src integrations/stirpes/tests` — passed.
- `pip wheel --no-deps --no-build-isolation integrations/stirpes` — built `sovereign_stirpes-0.1.0-py3-none-any.whl`.
- Installed wheel into an isolated target and imported `sovereign_stirpes` without importing any upstream Sovereign packages — passed.
- AST dependency-direction tests — passed.
- Actual adapter tests cover repository `ReasoningResult` / `MetaAssessment`, `CausalPoset` / `GeometryProfile`, `CompactGraphTransformer` output, `AuthorizationDecision`, and robotics `SafetyDecision`.

## Existing compatibility repair

The uploaded causal package initializer imported `.horizons`, but the repository contains `horizon.py`. The import was corrected to `.horizon` so the causal package and its tests can be imported. No causal behavior was changed.

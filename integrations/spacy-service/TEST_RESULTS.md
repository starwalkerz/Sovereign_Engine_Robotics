# Test results

Executed in the packaged repository environment on 2026-12-07.

- Integration tests: `4 passed`.
- Full repository suite: `333 passed` using `PYTHONPATH=. pytest -q` from the repository root.
- The integration tests mock HTTP responses; no live spaCy-backed service was contacted.
- No spaCy package installation, import, model download, or external service deployment was performed.

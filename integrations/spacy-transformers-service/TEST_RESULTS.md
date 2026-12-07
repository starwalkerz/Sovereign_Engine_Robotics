# Test results

Executed in the build environment on 2026-12-07:

- Integration unit tests: **4 passed**.
- Complete repository test suite: **333 passed**.
- Adapter wheel build: **passed** (`pip wheel --no-deps --no-build-isolation`).

Tests mock HTTP responses and cover request serialization, authentication header construction, response parsing, invalid schema rejection, input validation, and response-size limits. No live external service, spaCy installation, PyTorch installation, Hugging Face model, or GPU was used. A live deployment smoke test remains the responsibility of the operator.

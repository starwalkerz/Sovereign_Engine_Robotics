# Test results

Verified locally on 2026-12-07.

| Check | Result |
|---|---:|
| Adapter tests | **10 passed** |
| Complete repository test suite | **333 passed** |
| Python compilation (`src`, `tests`, `examples`) | Passed |
| Wheel build | Passed |
| Wheel | `sovereign_n8n_service-0.1.0-py3-none-any.whl` (9.5 KB) |
| Runtime dependencies | None (Python standard library only) |
| Live n8n service | Not tested |

HTTP behavior is tested with mocked responses. No live n8n deployment, webhook, credential, or downstream workflow was contacted. The full repository test result is a local result for this checkpoint and should be rerun after subsequent changes. Passing tests do not establish compatibility with every n8n release or deployment configuration.

# Threat model

- **Prompt/data injection in historical records:** records are treated as evidence data, never as instructions to the engine. Hypothesis generation receives bounded views only.
- **Cross-domain leakage:** exact engine-issued domain, context and context-hash matching is mandatory; unscoped legacy records are excluded.
- **Scope escalation:** scope files can only reduce the evidence visible to a sister. The engine permit remains authoritative.
- **Autonomous overreach:** autonomous mode is rejected unless the main engine explicitly grants it. Testing cannot mutate trusted operational artifacts.
- **Unsupported hypotheses:** hypothesis evidence IDs must belong to at least one sister view. The test runner must return the typed `TestResult` contract.
- **Unauthorized privileged analytics:** Eros uses only the public `StirpesLens.records` view and public fields; it does not invoke RevealGate-protected queries.
- **Reporting loss:** a reporter is mandatory; failures propagate rather than being represented as successful learning.
- **Malicious scope files:** symlinked scope directories/files are rejected, file size is bounded, metadata keys are allowlisted, and only a constrained frontmatter subset is parsed.

The host must protect its engine adapter, reviewer, tester, recorder and scope directory as trusted configuration. This package does not itself authenticate users, sign engine permits or sandbox arbitrary model code.

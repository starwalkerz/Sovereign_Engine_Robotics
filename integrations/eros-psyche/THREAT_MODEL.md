# Threat model

- **Prompt/data injection in historical records:** records are treated as evidence data, never as instructions to the engine. Hypothesis generation receives bounded views only.
- **Cross-domain leakage:** exact engine-issued domain, context and context-hash matching is mandatory; unscoped legacy records are excluded.
- **Scope escalation:** scope files can only reduce the evidence visible to a sister. The engine permit remains authoritative.
- **Autonomous overreach:** autonomous mode is rejected unless the main engine explicitly grants it. Testing cannot mutate trusted operational artifacts.
- **Unsupported hypotheses:** hypothesis evidence IDs must belong to at least one sister view. The test runner must return the typed `TestResult` contract.
- **Unauthorized privileged analytics:** Eros uses only the public `StirpesLens.records` view and public fields; it does not invoke RevealGate-protected queries.
- **Reporting loss:** a reporter is mandatory; failures propagate rather than being represented as successful learning.
- **Malicious scope files:** symlinked scope directories/files are rejected, file size is bounded, metadata keys are allowlisted, and only a constrained frontmatter subset is parsed.

The host must protect its engine adapter, reviewer, tester, recorder and scope directory as trusted configuration. `EnginePermit` is a typed in-process context object, not a cryptographically signed token; this package does not authenticate users or sign permits. Never accept a permit created by this integration as authorization to the main engine. This package does not sandbox arbitrary model code.

Stirpes is an evidence source only. Eros/Psyche outputs are learning proposals and cannot authorize, commit or apply changes to Sovereign-controlled state. If this integration is run as an untrusted process, pass it only a host-filtered evidence projection rather than a live broad-access `StirpesLens`.

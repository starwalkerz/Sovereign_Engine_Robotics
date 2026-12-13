# Threat Model

Threats include forged mastery payloads, stale or mismatched provenance, malicious external service responses, oversized responses, transport failure, and accidental authority escalation. Mitigations: strict endpoint allowlist, response byte cap, JSON envelope validation, fail-closed mastery checks, required provenance values, immutable proposal dataclasses, human/pending-review default, and no engine imports or state mutation.

Limitations: a boolean `verified` field received over an unauthenticated channel is not proof by itself. Use authenticated TLS, service identity, signed attestations or host-side evidence verification before treating mastery as trusted. `EnginePermit` is a caller-supplied typed marker, not a Sovereign permission; only the host's actual authorization mechanism can grant autonomous execution. Adapter output is never executable authority.

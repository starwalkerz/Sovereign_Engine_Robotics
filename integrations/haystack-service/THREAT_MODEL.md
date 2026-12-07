# Threat model

## Assets

- Sovereign's deterministic execution authority and policy state.
- The active skill, domain, context, and evidence projection.
- External service credentials and returned proposal data.

## Trust boundaries

The Haystack service is external and untrusted. Its output is a proposal only. The integration does not grant capabilities, execute actions, mutate engine state, or bypass the harness validator.

## Controls

- HTTPS is supported; operators should use HTTPS outside trusted local networks.
- Optional bearer credentials are supplied at runtime, never embedded in source.
- Request size is bounded by the prompt character limit; response size is bounded by `max_response_bytes`.
- HTTP failures, timeouts, invalid JSON, unexpected response shapes, and non-object proposals fail explicitly.
- The integration does not retry or silently change providers. Provider fallback is opt-in through `InterpreterEnsemble`.
- Consensus mode fails closed on any structured disagreement.

## Residual risks

The external service may retain prompts, expose data to its operators, return malicious or misleading content, or become unavailable. Operators must assess data handling, network controls, endpoint authentication, service isolation, model provenance, and pipeline configuration. The core engine's validation and authorization remain mandatory.

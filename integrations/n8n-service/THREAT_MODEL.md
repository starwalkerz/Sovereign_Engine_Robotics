# Threat model

## Assets

- n8n API key and workflow webhook endpoints.
- Sovereign authorization boundary and persistent records.
- Payload and result integrity.

## Threats and mitigations

- **Unauthorized workflow invocation:** invocation requires an explicit `WorkflowRegistry` contract; listing workflows does not grant permission.
- **Arbitrary URL/SSRF injection:** webhook paths are trusted contract data, not caller/model input; absolute URLs, query/fragment components, and parent traversal are rejected; resolved requests remain on the configured webhook origin.
- **Credential disclosure:** API key is accepted at runtime and sent only in the `X-N8N-API-KEY` header; never log it or commit it. Use HTTPS and secret storage.
- **Oversized payload/response:** contracts cap payload bytes; the client caps response bytes.
- **Malformed or hostile responses:** JSON is parsed, but returned values remain untrusted and must be validated by the caller against domain-specific schemas and policy.
- **Replay/duplicate side effects:** an optional `Idempotency-Key` is forwarded. This is not a guarantee unless the receiving n8n workflow and downstream operations enforce idempotency.
- **Timeout after side effect:** treat as `outcome_unknown`; reconcile with an external correlation key or execution record before retrying non-idempotent operations.
- **Overprivileged API key:** create a dedicated key with the narrowest scopes available. The adapter does not need workflow mutation or credential-management scopes.

## Out of scope

The adapter does not sandbox n8n workflows, audit third-party nodes, guarantee n8n availability, or provide a robotics safety control. n8n instance hardening and workflow governance remain operator responsibilities.

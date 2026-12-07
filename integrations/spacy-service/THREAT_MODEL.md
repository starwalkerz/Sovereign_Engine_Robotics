# Threat model

- **Untrusted NLP output:** Treat all response fields as external data. The adapter does not authorize actions or interpret results as policy.
- **Endpoint substitution / SSRF:** Endpoint URL is deployment configuration and must never be sourced from task text or model output. Restrict outbound network access at deployment level.
- **Transport exposure:** Use HTTPS and a secret bearer token on untrusted networks. The client does not log secrets.
- **Resource exhaustion:** Request text length, timeout and response byte size are bounded by configuration.
- **Malformed responses:** Invalid JSON, oversized bodies, non-object payloads and unsupported schema versions fail closed with `SpaCyServiceError`.
- **Model/pipeline risk:** Model selection and pipeline execution are outside this wrapper and must be governed by the external service operator.
- **Data handling:** Text sent to the endpoint may contain sensitive information; the host must ensure the service is approved for that data.

# Threat model

- **Endpoint redirection:** endpoint is trusted configuration and is never read from task content.
- **Credential exposure:** bearer key is read from environment; use a secret manager and HTTPS in deployment. Never log the key.
- **Oversized responses:** client reads at most the configured response limit plus one byte and rejects overflow.
- **Malformed/untrusted output:** JSON and schema envelope are validated; nested model outputs remain untrusted data and must pass host-side validation.
- **Denial of service:** timeout, text-length and response-byte limits are configurable. Operators should add rate limits and concurrency controls server-side.
- **Sensitive input:** text leaves the local engine boundary. Only send content to endpoints authorized to process it.
- **Model provenance:** the adapter does not verify model identity, weights, revision, or output correctness. The external operator must pin and document model/pipeline versions.

The adapter cannot grant execution authority. Transformer outputs are evidence only.

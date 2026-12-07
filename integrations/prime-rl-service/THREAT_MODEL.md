# Threat model

- Treat all remote response content as untrusted input.
- Use HTTPS and deployment-appropriate authentication outside local testing.
- Keep API credentials in environment/secret management, never source control.
- The client enforces a response-size cap and request timeout.
- HTTP errors are reported without returning response bodies that may contain
  sensitive service details.
- The wrapper does not retry automatically, preventing hidden duplicate
  inference requests or surprising load amplification.
- Remote output must pass through Sovereign's deterministic validation and
  authorization boundary before any action.
- The remote endpoint can observe prompts and associated metadata; operators
  must account for data handling and retention at that service.

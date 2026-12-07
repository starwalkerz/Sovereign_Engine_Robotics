# Architecture

`SpaCyTransformersClient` is a synchronous stdlib HTTP adapter. `SpaCyTransformersConfig` reads deployment configuration from environment variables. The service URL and optional model identifier are fixed at client construction; task text cannot redirect network requests.

Flow:

1. Sovereign host selects this optional capability and supplies text/output names.
2. Adapter validates the request envelope and posts JSON to the configured remote endpoint.
3. External service runs its independently managed spaCy pipeline and serializes selected transformer outputs.
4. Adapter bounds response bytes and validates the versioned response envelope.
5. Host engine decides how to validate, store, compare, or ignore returned evidence.

No import path from the Sovereign core points into this package. No third-party runtime dependency is declared. This contract is an integration boundary designed by this adapter, not an upstream official REST API.

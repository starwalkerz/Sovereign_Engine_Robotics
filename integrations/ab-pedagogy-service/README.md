# Sovereign AB Pedagogy Service Adapter

A zero-dependency Python 3.11+ client and proposal translator for a separately deployed `ab_pedagogy` HTTP service. Install this package independently; configure `SOVEREIGN_AB_PEDAGOGY_BASE_URL`, optional `SOVEREIGN_AB_PEDAGOGY_API_KEY`, `SOVEREIGN_AB_PEDAGOGY_TIMEOUT`, and `SOVEREIGN_AB_PEDAGOGY_MAX_RESPONSE_BYTES`. The service runs outside Sovereign (for example `python -m ab_pedagogy.service` in a separate environment).

The wrapper does not import Sovereign, Prime RL, or Eros/Psyche modules. Prime RL and Eros/Psyche bridges emit immutable, data-only proposals matching the public JSON/domain contract shapes. The Eros/Psyche adapter accepts a duck-typed host-issued EnginePermit and requires authorization plus exact domain/context provenance before marking a proposal autonomous. Even then the proposal remains `pending_review`; only the host's actual authorization/execution boundary can act on it.

The demo HTTP service is loopback-only by default and has no built-in API-key enforcement. HTTPS and an authenticated reverse proxy/service identity are required before remote deployment. A `verified` field alone is not a cryptographic attestation: the host must verify the service identity and evidence provenance independently.

# Architecture

`PrimeRLConfig` builds `PrimeRLClient`; the client serializes requests to the
external prime-rl inference router's OpenAI-compatible HTTP API. The only
runtime dependency is Python's standard library.

```text
Sovereign host
    |
    | explicit optional adapter call
    v
PrimeRLClient (this package; HTTP only)
    |
    | HTTPS /v1/chat/completions or /v1/models
    v
External prime-rl inference router
    |
    v
External vLLM inference engines
```

The adapter is not a trainer/orchestrator client. It has no local inference,
training, scheduling, persistence, or execution authority.

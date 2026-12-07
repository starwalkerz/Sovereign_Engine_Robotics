# Sovereign spaCy Transformers Service Adapter

Optional, standard-library-only HTTP client for a separately deployed service backed by a spaCy pipeline using [`spacy-transformers`](https://github.com/explosion/spacy-transformers).

## Strict scope: API wrapper only

This package does **not** import, vendor, install, or execute spaCy, `spacy-transformers`, PyTorch, Hugging Face Transformers, or any model. It contains only an HTTP client, configuration, contract documentation, tests, and an example. Runtime dependencies are zero (Python standard library only).

The adapter is MIT-licensed. The upstream `spacy-transformers` project is separately MIT-licensed; see its [repository](https://github.com/explosion/spacy-transformers) and [license](https://github.com/explosion/spacy-transformers/blob/master/LICENSE). No upstream source or model weights are copied here. Model packages and other pipeline components selected by the external operator may have separate terms, which remain the operator's responsibility.

## Important service boundary

`spacy-transformers` is a spaCy pipeline extension, not a standardized REST API. Its transformer component exposes transformer data through spaCy's `Doc` and transformer component interfaces. This adapter therefore defines a small versioned JSON contract for a remote service to implement; it does not claim that the upstream project provides the endpoint. The external service is independently deployed, configured, secured, and operated.

## Install

From this directory:

```bash
python -m pip install .
```

This installs only the adapter. It does not install spaCy or transformer dependencies.

## Configure

```bash
export SOVEREIGN_SPACY_TRANSFORMERS_API_URL="http://127.0.0.1:8001/v1/transformers/encode"
export SOVEREIGN_SPACY_TRANSFORMERS_MODEL="en_core_web_trf"
export SOVEREIGN_SPACY_TRANSFORMERS_API_KEY="optional-shared-secret"
```

Optional limits:

```bash
export SOVEREIGN_SPACY_TRANSFORMERS_TIMEOUT=120
export SOVEREIGN_SPACY_TRANSFORMERS_MAX_RESPONSE_BYTES=16000000
export SOVEREIGN_SPACY_TRANSFORMERS_MAX_TEXT_CHARACTERS=100000
```

## Use

```python
from sovereign_spacy_transformers import SpaCyTransformersConfig

client = SpaCyTransformersConfig.from_env().create_client()
result = client.encode(
    "Example text for transformer encoding.",
    outputs=["tokens", "wordpieces", "alignment", "last_hidden_state"],
)
print(result["outputs"])
```

The client returns JSON-compatible values without interpreting tensor semantics. The remote service is responsible for serializing arrays/tensors into JSON lists or objects and for enforcing model-specific limits.

## HTTP contract

The adapter sends `POST` to the configured endpoint with JSON content and accept headers. If configured, it sends `Authorization: Bearer <key>`.

Request:

```json
{
  "schema_version": "sovereign-spacy-transformers-request-v1",
  "request_id": "optional-correlation-id",
  "model": "en_core_web_trf",
  "text": "Example text for transformer encoding.",
  "outputs": ["tokens", "wordpieces", "alignment", "last_hidden_state"],
  "options": {}
}
```

`model` is omitted if not configured. Default outputs are `tokens`, `wordpieces`, `alignment`, and `last_hidden_state`. The service may support additional output names and documented options.

Successful response:

```json
{
  "schema_version": "sovereign-spacy-transformers-response-v1",
  "service": "spacy-transformers",
  "model": "en_core_web_trf",
  "outputs": {
    "tokens": ["Example", "text", "."],
    "wordpieces": ["Example", "text", "."],
    "alignment": [[0], [1], [2]],
    "last_hidden_state": [[0.1, 0.2], [0.3, 0.4], [0.5, 0.6]]
  }
}
```

The example numbers are illustrative only, not real model output. Hidden-state dimensions, pooling, alignment conventions, truncation and batching are model/pipeline-specific. The remote service must document these details. The wrapper validates only the versioned envelope and that `outputs` is an object; it does not validate or reinterpret arbitrary model tensors.

## Sovereign boundary

This is an optional representation/evidence acquisition adapter. It does not implement the Sovereign interpreter protocol, generate executable proposals, authorize actions, mutate skills, or change active domain/context. The host engine decides whether and how to consume returned representations through its existing deterministic validation path. Presence in `integrations/` does not activate it.

Treat the endpoint as trusted deployment configuration, never as user-controlled task input. Use HTTPS and authentication across untrusted networks, apply network access controls, and avoid sending sensitive text to an unauthorized service. Large hidden-state responses can be expensive; set conservative output and response-size limits.

## Tests

```bash
python -m pip install .[test]
pytest -q
```

Tests mock HTTP responses and do not require a live transformer service, spaCy, PyTorch, or model weights.

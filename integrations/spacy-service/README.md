# Sovereign spaCy Service Adapter

An optional, standard-library-only HTTP client for a separately deployed service that uses [spaCy](https://github.com/explosion/spaCy) to perform NLP. This package is an API wrapper only.

## Licensing and separation

- This integration contains no spaCy source code and does not import or install `spacy`.
- It does not bundle spaCy models, model weights, or third-party packages.
- Runtime dependencies: **none** (Python standard library only).
- The adapter is MIT-licensed under the repository's license. spaCy is independently MIT-licensed by its maintainers; see the [upstream license](https://github.com/explosion/spaCy/blob/master/LICENSE).
- The external service operator is responsible for installing spaCy, selecting models, deploying the HTTP service, and complying with the licenses of any separately selected models or components.

## Important API boundary

spaCy is a Python NLP library, not a universal official HTTP API. This adapter therefore does **not** assume an official spaCy REST endpoint. The operator must expose an HTTP endpoint implementing the JSON contract below (for example, a small service around a spaCy pipeline). The service can be deployed on another machine or container and managed independently.

## Install

From this directory:

```bash
python -m pip install .
```

This installs only the adapter. It does not install spaCy.

## Configure

```bash
export SOVEREIGN_SPACY_API_URL="http://127.0.0.1:8000/analyze"
export SOVEREIGN_SPACY_API_KEY="optional-shared-secret"
```

Optional limits:

```bash
export SOVEREIGN_SPACY_TIMEOUT=30
export SOVEREIGN_SPACY_MAX_RESPONSE_BYTES=2000000
export SOVEREIGN_SPACY_MAX_TEXT_CHARACTERS=100000
```

## Use

```python
from sovereign_spacy import SpaCyServiceConfig

client = SpaCyServiceConfig.from_env().create_client()
result = client.analyze(
    "Ada Lovelace wrote notes in London.",
    tasks=["entities", "sentences", "pos"],
)
print(result["results"])
```

## HTTP contract

The adapter sends `POST` to the configured endpoint with `Content-Type: application/json` and `Accept: application/json`. If configured, it sends `Authorization: Bearer <key>`.

Request:

```json
{
  "schema_version": "sovereign-spacy-request-v1",
  "request_id": "optional-correlation-id",
  "text": "Ada Lovelace wrote notes in London.",
  "tasks": ["entities", "sentences", "pos"],
  "options": {}
}
```

The `tasks` field is an explicit request to the external service. The default task names are `tokenize`, `sentences`, `entities`, `pos`, `dependencies`, `lemmatize`, and `textcat`. The service decides which tasks it actually supports and should return a clear HTTP error for unsupported tasks.

Successful response:

```json
{
  "schema_version": "sovereign-spacy-response-v1",
  "service": "spacy-backed-nlp",
  "pipeline": "en_core_web_sm",
  "results": {
    "entities": [
      {"text": "Ada Lovelace", "label": "PERSON", "start_char": 0, "end_char": 12}
    ],
    "sentences": ["Ada Lovelace wrote notes in London."],
    "pos": []
  }
}
```

`results` is deliberately opaque to the adapter: the service can return task-specific structured results without the client binding itself to a particular spaCy model, pipeline or `Doc` serialization. The service must return a JSON object and the exact response schema version shown above.

## Integration with Sovereign

This adapter is a data-acquisition / NLP utility boundary. It does not implement Sovereign's interpreter protocol and cannot create executable proposals, authorize actions, mutate skills, or change active domain/context. The host engine decides when NLP results are relevant and passes them through its normal evidence and validation paths.

The configured endpoint is trusted deployment configuration. Do not derive it from user task content. Use HTTPS and authentication when crossing an untrusted network; apply network-level access controls and avoid sending sensitive text to services that are not authorized to receive it.

## Tests

```bash
python -m pip install .[test]
pytest -q
```

Tests mock HTTP responses; they do not require a live spaCy service.

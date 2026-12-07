# Architecture

`SpaCyServiceClient` is a narrow outbound HTTP adapter. It serializes a versioned JSON request, applies configured limits and optional bearer authentication, performs one POST, and validates the versioned response envelope.

```text
Sovereign host
    |
    | explicit text + requested NLP tasks
    v
integrations/spacy-service
    |
    | HTTPS/HTTP JSON contract
    v
independently deployed service
    |
    v
spaCy pipeline + operator-selected model
```

The wrapper deliberately knows nothing about spaCy's Python classes, model packages, pipeline internals or licensing of optional model assets. The host remains responsible for provenance, domain/context scoping, evidence acceptance and all downstream decisions.

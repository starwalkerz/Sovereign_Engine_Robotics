# prime-rl external inference service adapter

An optional, standard-library-only HTTP client for a separately deployed
[Prime Intellect prime-rl](https://github.com/PrimeIntellect-ai/prime-rl)
inference service. This package is an API wrapper only. It does **not** install,
import, vendor, launch, or manage prime-rl, vLLM, training workers, GPUs, models,
or RL environments.

## Scope and service boundary

prime-rl documents a single client-facing inference router in front of its vLLM
engines. This adapter calls that router through its OpenAI-compatible endpoints:

- `POST /v1/chat/completions`
- `GET /v1/models`

Set the base URL to the router's origin, for example
`http://127.0.0.1:8000`. The exact host, port, authentication and model name are
deployment-specific. The external operator is responsible for deploying and
securing the service.

This wrapper does **not** claim to provide a REST API for prime-rl's trainer,
RL run lifecycle, checkpoint management, reward functions, or environment
orchestration. Those are not represented here as generic endpoints. If a
separate deployment exposes a documented control API, it should be wrapped as
a separate, explicitly configured capability rather than inferred here.

## Install

From this directory:

```bash
python -m pip install .
```

The package has no runtime dependencies and does not install prime-rl.

## Configure

```bash
export SOVEREIGN_PRIME_RL_BASE_URL="http://127.0.0.1:8000"
export SOVEREIGN_PRIME_RL_MODEL="your-served-model"
export SOVEREIGN_PRIME_RL_API_KEY="optional-token"
```

Optional limits:

```bash
export SOVEREIGN_PRIME_RL_TIMEOUT="120"
export SOVEREIGN_PRIME_RL_MAX_RESPONSE_BYTES="8000000"
```

## Use

```python
from sovereign_prime_rl import PrimeRLConfig

client = PrimeRLConfig.from_env().create_client()

response = client.chat_completions(
    [
        {"role": "system", "content": "Return a concise proposal."},
        {"role": "user", "content": "Summarize this observation."},
    ],
    temperature=0.2,
    max_tokens=512,
)

proposal_text = response["choices"][0]["message"]["content"]
```

List models exposed by the inference router:

```python
models = client.list_models()
```

The `extra_body` argument can pass through server-specific options supported
by the deployed vLLM-compatible router. Do not assume every vLLM option is
supported by every deployment.

## Sovereign boundary

The adapter returns remote inference output as data. It does not write engine
state, activate skills, authorize actions, or modify policy. The host engine
must validate any returned proposal through its existing deterministic
validation and authorization path. The integration is not imported or enabled
by the core merely because it exists in `integrations/`.

## Licensing

This adapter is independently written and MIT-licensed. It contains no
prime-rl source code, copied implementation, model weights, or runtime
components. **The upstream prime-rl project is Apache-2.0 licensed, not MIT.**
Using or deploying prime-rl remains subject to its upstream license and any
separate model, dataset, or infrastructure terms. This adapter's MIT license
does not relicense prime-rl or its dependencies.

## Verification

The included tests mock HTTP responses. They do not contact a live prime-rl
service or validate a GPU deployment.

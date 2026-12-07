# Sovereign Engine — Haystack service integration

An optional, dependency-free HTTP adapter for using an **externally running Haystack pipeline** as a Sovereign interpreter. It lives entirely under `integrations/haystack-service/`; the Sovereign core does not import it, install Haystack, start a service, or require credentials.

## Boundary and deployment model

This package targets a Haystack pipeline exposed through **Hayhooks' OpenAI-compatible chat-completions API**. Configure the full chat-completions URL, for example:

```text
http://127.0.0.1:1416/v1/chat/completions
```

The URL above is an example only; use the endpoint published by your own Hayhooks deployment. The external service owns Haystack, pipeline components, model providers, retrieval stores, and their dependencies. This adapter owns only request translation and response validation.

The adapter uses Python's standard library. It does not import `haystack-ai`, `hayhooks`, `requests`, or any provider SDK. Install and operate Haystack/Hayhooks separately according to their documentation.

## Install this integration

From this directory:

```bash
python -m pip install .
```

For its tests:

```bash
python -m pip install .[test]
python -m pytest -q
```

## Configure the external endpoint

Set the endpoint and model name in the environment. The API key is optional and is sent as a Bearer token only when configured.

```bash
export SOVEREIGN_HAYSTACK_CHAT_URL="http://127.0.0.1:1416/v1/chat/completions"
export SOVEREIGN_HAYSTACK_MODEL="sovereign-pipeline"
# Optional, if your service requires bearer authentication:
export SOVEREIGN_HAYSTACK_API_KEY="..."
# Optional; default is 180 seconds:
export SOVEREIGN_HAYSTACK_TIMEOUT="180"
```

Windows PowerShell equivalents:

```powershell
$env:SOVEREIGN_HAYSTACK_CHAT_URL = "http://127.0.0.1:1416/v1/chat/completions"
$env:SOVEREIGN_HAYSTACK_MODEL = "sovereign-pipeline"
$env:SOVEREIGN_HAYSTACK_API_KEY = "..."
```

## Use it as the interpreter

The host application supplies the same immutable `skill`, `context`, and `task` inputs that it supplies to its local interpreter:

```python
from sovereign_haystack import HaystackConfig, HaystackInterpreter

haystack = HaystackInterpreter(client=HaystackConfig.from_env().create_client())

# Pass `haystack` to the same harness/interpreter slot normally occupied by
# the local OllamaInterpreter. The adapter implements interpret(skill, context, task).
```

The adapter returns a JSON object as an **untrusted proposal**. Sovereign's existing proposal validation, capability checks, policy gates, persistence, and execution flow remain authoritative. The adapter cannot execute actions or grant capabilities.

## Use Haystack alongside a local LLM

The integration provides explicit composition policies. Supply the existing local interpreter and the Haystack interpreter:

```python
from sovereign_haystack import InterpreterEnsemble

# Try the local interpreter first; use Haystack only if it raises.
combined = InterpreterEnsemble(local_interpreter, haystack, mode="primary_fallback")

# Or call both. Accept a proposal only if their normalized JSON outputs match.
# A disagreement raises InterpreterDisagreement and fails closed for host review.
consensus = InterpreterEnsemble(local_interpreter, haystack, mode="consensus")
```

`primary_fallback` does not silently merge proposals. `consensus` does not average, vote on, or merge actions: exact structured agreement is required. If the two providers disagree, the integration raises `InterpreterDisagreement`; the host harness handles that failure through its normal rejected-execution path.

## Scope and security properties

- The adapter forwards only the harness-provided skill, task, language, and context projection; it does not discover or redefine the active domain.
- It does not add tools, capabilities, permissions, or execution paths.
- API keys are read from runtime configuration and are not written to files or logs by this package.
- Responses are bounded by `max_response_bytes`, decoded as JSON, and required to contain an OpenAI-compatible `choices[0].message.content` string containing a JSON object.
- Transport, malformed response, and prompt-size errors are explicit failures; no local-model fallback is implicit. Configure `InterpreterEnsemble` when fallback behavior is desired.
- Remote service availability, model behavior, data residency, and external pipeline security remain the operator's responsibility.

## Compatibility

Python 3.11+. The integration is intentionally decoupled from Sovereign imports and can be installed/tested independently. Its `HaystackInterpreter` structurally implements Sovereign's `interpret(skill, context, task)` protocol.

## References

- [Haystack](https://github.com/deepset-ai/haystack)
- [Haystack deployment](https://docs.haystack.deepset.ai/docs/deployment)
- [Hayhooks](https://github.com/deepset-ai/hayhooks)

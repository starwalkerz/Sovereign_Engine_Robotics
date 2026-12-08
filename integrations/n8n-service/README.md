# Sovereign n8n Service Adapter

An optional, independently installable MIT-licensed HTTP adapter for an **external n8n deployment**. This package does not install, import, embed, vendor, modify, or redistribute n8n. It has no runtime dependencies beyond the Python standard library.

## Boundary and supported operations

- Discover workflows with the n8n public REST API (`GET /api/v1/workflows`).
- Retrieve workflow metadata (`GET /api/v1/workflows/{id}`).
- Invoke only explicitly allowlisted workflows through their configured **production Webhook node URLs**.
- List execution records (`GET /api/v1/executions`) and retrieve an execution (`GET /api/v1/executions/{id}`).

The adapter deliberately does **not** call n8n's private `/rest` routes, manage credentials, create/edit/activate/delete workflows, or assume a public REST endpoint exists to start arbitrary workflow executions. Workflow invocation is through an n8n Webhook trigger. Configure the workflow's Webhook node to return a JSON response if the caller needs a synchronous result. For longer-running work, have the workflow return an acknowledgement/correlation value and use a separately designed callback or execution-inspection process; the adapter does not pretend that every webhook response contains an execution ID.

## Install

```bash
cd integrations/n8n-service
python -m pip install .
```

This installs only `sovereign-n8n-service`, not n8n.

Run the isolated adapter tests from this directory:

```bash
python -m pytest -q tests
```

## Configure

Create an n8n API key in **Settings → n8n API**. Use a key with the minimum available scopes. The API key is sent in `X-N8N-API-KEY`.

```bash
export SOVEREIGN_N8N_API_BASE_URL="https://n8n.example.com/api/v1"
export SOVEREIGN_N8N_API_KEY="your-api-key"
# Optional; defaults to the origin of the API URL.
export SOVEREIGN_N8N_WEBHOOK_BASE_URL="https://n8n.example.com"
export SOVEREIGN_N8N_TIMEOUT="30"
export SOVEREIGN_N8N_MAX_RESPONSE_BYTES="8000000"
```

For self-hosted instances mounted under a URL prefix, set the webhook base URL to the externally reachable base that serves `/webhook/...` (or the configured webhook path). Keep API and webhook base URLs operator-controlled.

## Read-only discovery example

```python
from sovereign_n8n import N8nConfig

client = N8nConfig.from_env().create_client()
workflows = client.list_workflows(active=True)
print(workflows)
```

For production workflow invocation, use the Sovereign-controlled process worker
below. Do not expose the low-level invocation client to a model, skill or
untrusted plugin. Workflow IDs and webhook paths must remain operator-configured;
model output may supply only the validated action payload.

## Security and authority

- The adapter is inert until explicitly configured and called.
- Invocation is allowlist-only; workflow discovery does not grant invocation permission.
- API key and endpoint configuration are supplied by the operator, not embedded in source or prompts.
- Use HTTPS outside local development and protect the API key as a secret.
- Validate all returned data before using it. n8n output is untrusted external input.
- Sovereign remains responsible for authorization, policy checks, durable state, reconciliation, and accepting or rejecting outcomes.
- Do not use this adapter as a robotics actuation or safety gateway.

## Licensing

This adapter is independently authored and MIT-licensed. n8n is a separate, source-available product; its self-hosted Community Edition is governed by the Sustainable Use License (SUL), not MIT or an OSI-approved open-source license. n8n Cloud and Enterprise have separate terms. This adapter does not relicense n8n or grant rights to operate an n8n deployment. Review [n8n's current license guidance](https://support.n8n.io/article/can-i-use-your-license-for-my-use-case) and [legal terms](https://n8n.io/legal/) for the intended deployment and business model.

## Sovereign-controlled process invocation (recommended)

For production use, do not expose `N8nClient` or its API key to an LLM, skill,
third-party plugin or arbitrary application callback. Invoke n8n through the
optional `integrations/external-process-bridge/` package instead. Sovereign's
normal planner, validator, authorization and dispatcher decide whether the
workflow action is permitted; only then does the generic bridge start the
separate n8n worker process.

Install this adapter in the worker's own virtual environment and set `command`
to that environment's absolute Python executable (on Windows, for example,
`C:/sovereign-workers/n8n/Scripts/python.exe`). Configure these
environment variables for the worker process only:

- `SOVEREIGN_N8N_API_BASE_URL`
- `SOVEREIGN_N8N_API_KEY`
- `SOVEREIGN_N8N_WEBHOOK_BASE_URL` (optional)
- `SOVEREIGN_N8N_WORKFLOWS_JSON`

`SOVEREIGN_N8N_WORKFLOWS_JSON` is an operator-controlled JSON array. Example:

```json
[
  {
    "action_type": "customer.notify",
    "workflow_id": "wf-customer-notify",
    "webhook_path": "webhook/customer-notify",
    "required_input_fields": ["recipient_ref", "message"],
    "required_output_fields": ["accepted"],
    "max_payload_bytes": 100000
  }
]
```

Register a process worker in the Sovereign host:

```python
from sovereign.capabilities import IntegrationDefinition, install_integration
from sovereign_process_bridge import ProcessIntegrationAdapter, ProcessSpec

adapter = ProcessIntegrationAdapter({
    "customer.notify": ProcessSpec(
        command=("/opt/sovereign-workers/n8n/bin/python", "-m", "sovereign_n8n.worker"),
        timeout_seconds=30,
        max_request_bytes=256_000,
        max_response_bytes=1_000_000,
        env={
            "PATH": "/usr/bin:/bin",
            "SOVEREIGN_N8N_API_BASE_URL": "https://n8n.example/api/v1",
            "SOVEREIGN_N8N_API_KEY": "<worker-scoped-secret>",
            "SOVEREIGN_N8N_WEBHOOK_BASE_URL": "https://n8n.example",
            "SOVEREIGN_N8N_WORKFLOWS_JSON": "<operator-configured-json>",
        },
    ),
})

install_integration(
    IntegrationDefinition(
        integration_id="n8n-customer-workflows",
        version="1.0.0",
        description="Allowlisted n8n customer workflows",
        action_types=("customer.notify",),
    ),
    adapter,
    action_registry,
)
```

The request contains an `action_type`, not a workflow ID or webhook URL. The
worker maps that action type to the fixed operator configuration and obtains
the idempotency key from Sovereign's dispatch context. The n8n API credential
is present only in the worker process environment. The worker emits one JSON
response and exits.

The low-level `N8nClient.execute_workflow()` method remains available for
transport-level tests and trusted administrative tooling. It does not itself
prove Sovereign authorization. Do not call it directly from model-facing or
untrusted code.

A separate process is not automatically a sandbox. Run the worker under a
dedicated OS identity/container, restrict its filesystem and network access,
and scope the n8n credential to only the required instance operations. n8n
workflows must not possess credentials that let them bypass Sovereign for
Sovereign-controlled actions; those actions must be requested back through
Sovereign and independently authorized.

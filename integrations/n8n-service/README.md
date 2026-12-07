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

## Example

```python
from sovereign_n8n import N8nConfig, WorkflowContract, WorkflowRegistry

registry = WorkflowRegistry.from_contracts([
    WorkflowContract(
        workflow_id="42",
        webhook_path="webhook/customer-intake",
        required_input_fields=("customer_id", "request"),
        required_output_fields=("accepted",),
    )
])

client = N8nConfig.from_env().create_client(registry=registry)

# Read-only discovery through the public API.
workflows = client.list_workflows(active=True)

# Invoke only the preconfigured workflow contract.
result = client.execute_workflow(
    "42",
    {"customer_id": "cust-123", "request": "Please arrange a callback."},
    idempotency_key="case-2026-00042",
)
print(result)
```

`workflow_id` is an operator-defined registry key and is not used to construct the webhook URL. The webhook path is separately configured in trusted code/configuration; an LLM or caller cannot supply an arbitrary URL. The idempotency header is forwarded to n8n, but duplicate suppression depends on support and configuration at the receiving workflow/service boundary.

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

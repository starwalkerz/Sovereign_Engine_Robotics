# Sovereign Chatwoot Service Adapter

Optional, independently installable MIT-licensed HTTP adapter for an external Chatwoot deployment. It does not install, import, bundle, modify or redistribute Chatwoot. Runtime dependencies are Python standard library only.

## Supported operations

- List conversations, optionally filtered by status and page.
- Retrieve one conversation.
- Create an outgoing conversation message, optionally private.
- List account inboxes.
- Search contacts.

The adapter uses Chatwoot's documented account-scoped `/api/v1/accounts/{account_id}/...` API. It does not create accounts, manage users, change inbox configuration, or run Chatwoot's internal agent/automation runtime.

## Install and configure

```bash
cd integrations/chatwoot-service
python -m pip install .
```

Configure the isolated worker environment:

```bash
SOVEREIGN_CHATWOOT_BASE_URL=https://chatwoot.example
SOVEREIGN_CHATWOOT_ACCOUNT_ID=1
SOVEREIGN_CHATWOOT_API_TOKEN=<scoped-api-token>
SOVEREIGN_CHATWOOT_ACTIONS_JSON='[{"action_type":"support.list","operation":"list_conversations"},{"action_type":"support.reply","operation":"create_message","required_fields":["conversation_id","content"]}]'
```

`SOVEREIGN_CHATWOOT_ACTIONS_JSON` is operator-controlled. The caller supplies only the action type and operation payload; it cannot select an API URL, account, endpoint or arbitrary HTTP method. Available operation names are `list_conversations`, `get_conversation`, `create_message`, `list_inboxes`, and `search_contacts`.

## Bridge integration

The worker implements the existing `integrations/external-process-bridge/` protocol version 1: one JSON request on stdin, one correlated JSON response on stdout, diagnostics/errors encoded in the response. It validates `request_id`, `action_type`, payload shape and Sovereign dispatch context, including the idempotency key. Example registration (adapt the action types to the operator allowlist):

```python
import sys
from sovereign.capabilities import IntegrationDefinition, install_integration
from sovereign_process_bridge import ProcessIntegrationAdapter, ProcessSpec

adapter = ProcessIntegrationAdapter({
    "support.reply": ProcessSpec(
        command=("/opt/sovereign-workers/chatwoot/bin/python", "-m", "sovereign_chatwoot.worker"),
        timeout_seconds=25,
        max_request_bytes=256_000,
        max_response_bytes=2_100_000,
        env={
            "PATH": "/usr/bin:/bin",
            "SOVEREIGN_CHATWOOT_BASE_URL": "https://chatwoot.example",
            "SOVEREIGN_CHATWOOT_ACCOUNT_ID": "1",
            "SOVEREIGN_CHATWOOT_API_TOKEN": "<worker-scoped-secret>",
            "SOVEREIGN_CHATWOOT_ACTIONS_JSON": "<operator-configured-json>",
        },
    ),
})
install_integration(IntegrationDefinition(
    integration_id="chatwoot-service", version="1.0.0",
    description="Allowlisted external Chatwoot operations",
    action_types=("support.reply",),
), adapter, action_registry)
```

Install this package only in the worker's own environment. The API token is not passed in action payloads. Treat every returned Chatwoot record/message as untrusted external content. Sovereign independently authorizes any subsequent action.

## Security and licensing

Use HTTPS and a minimum-scope API token. Do not grant the Chatwoot worker access to Sovereign's database, source tree, credentials or control sockets. A subprocess boundary alone is not an OS sandbox; use a dedicated OS identity/container and restrict filesystem/network access. This adapter is independently authored and MIT-licensed; Chatwoot remains a separate product under its own license and terms.

Run tests with `python -m unittest discover -s tests -v`.

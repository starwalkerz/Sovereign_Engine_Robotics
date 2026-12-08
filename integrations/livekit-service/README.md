# Sovereign LiveKit Service Adapter

Optional, independently installable MIT-licensed adapter for an external LiveKit Server deployment. It does not install, import, bundle, modify or redistribute LiveKit Server or the LiveKit Agents SDK. Runtime dependencies are Python standard library only.

## Scope

The adapter calls LiveKit's HTTP/Twirp Server API and supports room listing/creation/deletion, participant listing/removal, and agent dispatch listing/creation. It does not host agents, run voice pipelines, bundle the Agents SDK, install LiveKit Server, or provide realtime media transport. Voice/video media and agent runtimes remain inside the independently operated LiveKit deployment.

The client creates short-lived HS256 API JWTs from the operator-provided LiveKit API key and secret. The grants are limited to server API room operations (`roomList`, `roomCreate`, `roomAdmin`). Protect the API secret as a credential.

## Install and configure

```bash
cd integrations/livekit-service
python -m pip install .
```

Worker-only environment:

```bash
SOVEREIGN_LIVEKIT_URL=https://livekit.example
SOVEREIGN_LIVEKIT_API_KEY=<api-key>
SOVEREIGN_LIVEKIT_API_SECRET=<api-secret>
SOVEREIGN_LIVEKIT_ACTIONS_JSON='[{"action_type":"voice.rooms.list","operation":"list_rooms"},{"action_type":"voice.room.create","operation":"create_room","required_fields":["name"]},{"action_type":"voice.agent.dispatch","operation":"create_agent_dispatch","required_fields":["room","agent_name"]}]'
```

The operator-controlled allowlist supports `list_rooms`, `create_room`, `delete_room`, `list_participants`, `remove_participant`, `create_agent_dispatch`, and `list_agent_dispatches`. The caller cannot supply a URL, Twirp service/method, credential or arbitrary grant.

## Bridge integration

The one-shot worker implements the existing `integrations/external-process-bridge/` protocol version 1: one JSON request on stdin and one correlated JSON response on stdout. It validates the exact envelope, request ID, action type, operation-specific payload and Sovereign execution context/idempotency key.

```python
from sovereign.capabilities import IntegrationDefinition, install_integration
from sovereign_process_bridge import ProcessIntegrationAdapter, ProcessSpec

adapter = ProcessIntegrationAdapter({
    "voice.agent.dispatch": ProcessSpec(
        command=("/opt/sovereign-workers/livekit/bin/python", "-m", "sovereign_livekit.worker"),
        timeout_seconds=30,
        max_request_bytes=256_000,
        max_response_bytes=2_100_000,
        env={
            "PATH": "/usr/bin:/bin",
            "SOVEREIGN_LIVEKIT_URL": "https://livekit.example",
            "SOVEREIGN_LIVEKIT_API_KEY": "<worker-scoped-key>",
            "SOVEREIGN_LIVEKIT_API_SECRET": "<worker-scoped-secret>",
            "SOVEREIGN_LIVEKIT_ACTIONS_JSON": "<operator-configured-json>",
        },
    ),
})
install_integration(IntegrationDefinition(
    integration_id="livekit-service", version="1.0.0",
    description="Allowlisted external LiveKit room and agent operations",
    action_types=("voice.agent.dispatch",),
), adapter, action_registry)
```

Install this adapter only in the isolated worker environment. The API secret never appears in an action payload. Treat all LiveKit responses and agent metadata as untrusted. Agent dispatch is a request to the external LiveKit deployment; it is not proof that an agent successfully connected or completed a task.

## Security and licensing

Use HTTPS and narrowly scoped API keys. Run the worker under a dedicated OS identity/container, restrict filesystem/network access, and do not expose Sovereign state or control sockets. The subprocess boundary alone is not a sandbox. This adapter is independently authored and MIT-licensed; LiveKit Server and its Agents SDK remain separate upstream products under their respective licenses and terms.

Run tests with `python -m unittest discover -s tests -v`.

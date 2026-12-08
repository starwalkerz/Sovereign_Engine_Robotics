# Sovereign External Process Bridge

Optional MIT-licensed adapter for running untrusted or independently maintained
integration implementations outside the Sovereign Python process.

## Boundary

Sovereign imports only this small, generic bridge package. It does **not** import
the external worker's Python package or executable implementation. After the
normal Sovereign planning, validation, authorization and dispatch stages, the
bridge sends one bounded JSON request to a configured worker process and accepts
one correlated JSON response.

The worker receives only:

- protocol version and request correlation ID;
- the already-dispatched action type and canonical JSON payload;
- execution/task/plan identifiers, action ordinal and idempotency key.

It receives no Python object references, registry, policy, database handle,
callback or kernel API. Its output is an action result, not a new authorization.
The worker cannot approve another action merely by returning a successful result.
Any subsequent action must independently pass through Sovereign.

## Install and register

Install this optional package in the Sovereign host environment. It has no third-
party runtime dependencies and does not change the root project dependencies.

```python
import sys
from sovereign.capabilities import IntegrationDefinition, install_integration
from sovereign_process_bridge import ProcessIntegrationAdapter, ProcessSpec

adapter = ProcessIntegrationAdapter({
    "customer.notify": ProcessSpec(
        command=(sys.executable, "-m", "my_external_worker"),
        timeout_seconds=20,
        max_request_bytes=256_000,
        max_response_bytes=256_000,
        env={
            "PATH": "/usr/bin:/bin",
            "WORKER_CONFIG": "/etc/sovereign/customer-worker.json",
        },
    ),
})

definition = IntegrationDefinition(
    integration_id="customer-worker",
    version="1.0.0",
    description="Isolated customer notification worker",
    action_types=("customer.notify",),
)
install_integration(definition, adapter, action_registry)
```

The command is an argv tuple. Shell execution is never used. The child receives
only the explicitly supplied environment; the parent environment is not copied.
Use an absolute interpreter/executable path and install the worker in its own
virtual environment.

## Wire protocol

One process is started per action. The bridge writes one UTF-8 JSON object to
stdin and expects one UTF-8 JSON object on stdout. Worker diagnostics belong on
stderr (which the bridge discards).

Request:

```json
{
  "protocol_version": 1,
  "request_id": "execution-id:0",
  "action_type": "customer.notify",
  "payload": {"recipient_ref": "contact-123"},
  "context": {
    "execution_id": "execution-id",
    "task_id": "task-id",
    "plan_id": "plan-id",
    "action_ordinal": 0,
    "idempotency_key": "execution-id:0"
  }
}
```

Success response:

```json
{"protocol_version":1,"request_id":"execution-id:0","success":true,"output":{"accepted":true}}
```

Failure response:

```json
{"protocol_version":1,"request_id":"execution-id:0","success":false,"error_code":"WORKER_REJECTED","error_message":"Request could not be completed."}
```

The protocol is intentionally narrow. It has no command-discovery, policy-update,
permission-grant, arbitrary callback or nested-dispatch operation. The action type
and worker command are operator configuration, never model-generated fields.

## Security and deployment requirements

A process boundary is not, by itself, an OS security sandbox. A child process
started under the same OS identity may still access that identity's files,
credentials and network permissions. For untrusted workers:

- run under a dedicated OS user/container or equivalent sandbox;
- mount only the worker's required files and configuration;
- provide only narrowly scoped credentials;
- restrict outbound network access;
- do not mount Sovereign's database, source tree, secrets or control sockets;
- apply OS/container CPU, memory and process limits;
- use a dedicated worker virtual environment and pinned dependencies.

The bridge enforces no shell, explicit environment, request/response byte limits,
timeouts, protocol versioning and response correlation. It does not claim to
protect against a compromised host or a worker running with excessive OS rights.

In-process `IntegrationAdapter` implementations remain supported for code the
operator explicitly trusts. They are not a sandbox and must not be used for
untrusted third-party plugin code.

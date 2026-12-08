"""Register an n8n worker behind Sovereign's normal dispatch boundary."""
from __future__ import annotations


from sovereign.capabilities import IntegrationDefinition, install_integration
from sovereign_process_bridge import ProcessIntegrationAdapter, ProcessSpec


def register_n8n_workflow_worker(action_registry) -> None:
    """Register one fixed action-to-workflow mapping.

    Install ``sovereign-n8n-service`` in the worker environment and provide the
    SOVEREIGN_N8N_* configuration variables through a restricted deployment
    environment. Do not pass an API key to model-facing code.
    """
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
                "SOVEREIGN_N8N_WORKFLOWS_JSON": (
                    '[{"action_type":"customer.notify",'
                    '"workflow_id":"wf-customer-notify",'
                    '"webhook_path":"webhook/customer-notify",'
                    '"required_input_fields":["recipient_ref","message"]}]'
                ),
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

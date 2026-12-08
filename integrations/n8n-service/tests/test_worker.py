from __future__ import annotations
import os
import unittest
from unittest.mock import patch

from sovereign_n8n.worker import handle
from sovereign_n8n.errors import N8nWorkflowNotAllowed


class FakeClient:
    def __init__(self):
        self.calls = []

    def execute_workflow(self, workflow_id, payload, *, idempotency_key=None):
        self.calls.append((workflow_id, dict(payload), idempotency_key))
        return {"accepted": True}


class N8nWorkerTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {
            "SOVEREIGN_N8N_API_BASE_URL": "https://n8n.example/api/v1",
            "SOVEREIGN_N8N_API_KEY": "worker-secret",
            "SOVEREIGN_N8N_WORKFLOWS_JSON": (
                '[{"action_type":"customer.notify",'
                '"workflow_id":"wf-fixed",'
                '"webhook_path":"webhook/customer-notify",'
                '"required_input_fields":["recipient_ref"]}]'
            ),
        })
        self.env.start()
        self.addCleanup(self.env.stop)

    @patch("sovereign_n8n.worker.N8nConfig.create_client")
    def test_action_type_maps_to_operator_configured_workflow(self, create_client):
        fake = FakeClient()
        create_client.return_value = fake
        response = handle({
            "protocol_version": 1,
            "request_id": "exec-1:0",
            "action_type": "customer.notify",
            "payload": {"recipient_ref": "contact-1"},
            "context": {
                "execution_id": "exec-1", "task_id": "task-1", "plan_id": "plan-1",
                "action_ordinal": 0, "idempotency_key": "exec-1:0",
            },
        })
        self.assertTrue(response["success"])
        self.assertEqual(fake.calls, [("wf-fixed", {"recipient_ref": "contact-1"}, "exec-1:0")])

    @patch("sovereign_n8n.worker.N8nConfig.create_client")
    def test_unconfigured_action_type_is_rejected(self, create_client):
        with self.assertRaises(N8nWorkflowNotAllowed):
            handle({
                "protocol_version": 1,
                "request_id": "exec-1:0",
                "action_type": "arbitrary.workflow",
                "payload": {},
                "context": {
                    "execution_id": "exec-1", "task_id": "task-1", "plan_id": "plan-1",
                    "action_ordinal": 0, "idempotency_key": "exec-1:0",
                },
            })
        create_client.assert_not_called()

    @patch("sovereign_n8n.worker.N8nConfig.create_client")
    def test_caller_cannot_override_workflow_routing(self, create_client):
        request = {
            "protocol_version": 1,
            "request_id": "exec-1:0",
            "action_type": "customer.notify",
            "payload": {"recipient_ref": "contact-1"},
            "context": {
                "execution_id": "exec-1", "task_id": "task-1", "plan_id": "plan-1",
                "action_ordinal": 0, "idempotency_key": "exec-1:0",
            },
            "workflow_id": "attacker-selected-workflow",
        }
        with self.assertRaisesRegex(ValueError, "unexpected fields"):
            handle(request)
        create_client.assert_not_called()

    def test_missing_idempotency_context_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "idempotency"):
            handle({
                "protocol_version": 1,
                "request_id": "exec-1:0",
                "action_type": "customer.notify",
                "payload": {"recipient_ref": "contact-1"},
                "context": {
                    "execution_id": "exec-1", "task_id": "task-1", "plan_id": "plan-1",
                    "action_ordinal": 0, "idempotency_key": "",
                },
            })


if __name__ == "__main__":
    unittest.main()

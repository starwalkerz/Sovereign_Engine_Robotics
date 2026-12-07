from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from sovereign_n8n import (
    N8nClient,
    N8nServiceError,
    N8nWorkflowNotAllowed,
    WorkflowContract,
    WorkflowRegistry,
)


class FakeResponse:
    def __init__(self, value):
        self.raw = value if isinstance(value, bytes) else json.dumps(value).encode()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, size=-1):
        return self.raw[:size]


def client(registry=None):
    return N8nClient(
        "https://automation.example/api/v1",
        "test-secret",
        webhook_base_url="https://automation.example",
        registry=registry,
    )


class N8nClientTests(unittest.TestCase):
    @patch("sovereign_n8n.client.urlopen")
    def test_list_workflows_uses_public_api_and_api_key_header(self, mocked):
        mocked.return_value = FakeResponse({"data": [{"id": "1"}], "nextCursor": None})
        result = client().list_workflows(active=True, limit=20)
        self.assertEqual(result["data"][0]["id"], "1")
        request = mocked.call_args.args[0]
        self.assertIn("/api/v1/workflows?", request.full_url)
        self.assertEqual(request.get_header("X-n8n-api-key"), "test-secret")

    @patch("sovereign_n8n.client.urlopen")
    def test_get_workflow_quotes_identifier(self, mocked):
        mocked.return_value = FakeResponse({"id": "abc/def"})
        client().get_workflow("abc/def")
        self.assertIn("abc%2Fdef", mocked.call_args.args[0].full_url)

    @patch("sovereign_n8n.client.urlopen")
    def test_execute_only_allowlisted_workflow(self, mocked):
        registry = WorkflowRegistry.from_contracts([
            WorkflowContract("wf-1", "webhook/approved", ("request",), ("accepted",))
        ])
        mocked.return_value = FakeResponse({"accepted": True})
        result = client(registry).execute_workflow(
            "wf-1", {"request": "hello"}, idempotency_key="request-1"
        )
        self.assertTrue(result["accepted"])
        request = mocked.call_args.args[0]
        self.assertEqual(request.full_url, "https://automation.example/webhook/approved")
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("Idempotency-key"), "request-1")
        self.assertEqual(json.loads(request.data), {"request": "hello"})
        self.assertEqual(request.get_header("X-n8n-api-key"), "test-secret")

    def test_unregistered_workflow_is_rejected_without_http(self):
        with self.assertRaises(N8nWorkflowNotAllowed):
            client().execute_workflow("not-approved", {})

    def test_missing_input_field_is_rejected(self):
        registry = WorkflowRegistry.from_contracts([
            WorkflowContract("wf-1", "webhook/approved", ("request",))
        ])
        with self.assertRaisesRegex(ValueError, "request"):
            client(registry).execute_workflow("wf-1", {})

    @patch("sovereign_n8n.client.urlopen")
    def test_missing_output_field_is_rejected(self, mocked):
        registry = WorkflowRegistry.from_contracts([
            WorkflowContract("wf-1", "webhook/approved", (), ("accepted",))
        ])
        mocked.return_value = FakeResponse({"other": True})
        with self.assertRaises(N8nServiceError):
            client(registry).execute_workflow("wf-1", {})

    def test_webhook_path_traversal_and_absolute_url_rejected(self):
        with self.assertRaises(ValueError):
            WorkflowContract("wf-1", "../admin")
        with self.assertRaises(ValueError):
            WorkflowContract("wf-1", "https://evil.example/hook")

    @patch("sovereign_n8n.client.urlopen")
    def test_list_executions_and_get_execution(self, mocked):
        mocked.side_effect = [FakeResponse({"data": []}), FakeResponse({"id": "9"})]
        c = client()
        c.list_executions(workflow_id="wf-1", status="success")
        c.get_execution("9", include_data=True)
        self.assertIn("workflowId=wf-1", mocked.call_args_list[0].args[0].full_url)
        self.assertIn("includeData=true", mocked.call_args_list[1].args[0].full_url)

    def test_limits_and_configuration_validation(self):
        with self.assertRaises(ValueError):
            client().list_workflows(limit=251)
        with self.assertRaises(ValueError):
            N8nClient("file:///tmp/api", "secret")
        with self.assertRaises(ValueError):
            N8nClient("https://example.test/api/v1", "")

    @patch("sovereign_n8n.client.urlopen")
    def test_response_size_limit(self, mocked):
        mocked.return_value = FakeResponse({"large": "x" * 100})
        c = N8nClient("https://example.test/api/v1", "secret", max_response_bytes=10)
        with self.assertRaisesRegex(N8nServiceError, "size limit"):
            c.list_workflows()


if __name__ == "__main__":
    unittest.main()

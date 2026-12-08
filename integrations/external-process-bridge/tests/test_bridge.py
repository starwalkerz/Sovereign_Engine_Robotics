from __future__ import annotations
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from sovereign.runtime.dispatcher import ActionContext, ActionResult, ActionDispatcher, ActionRegistry
from sovereign.capabilities import IntegrationDefinition, install_integration
from sovereign.harness.planning import PlannedAction
from sovereign_process_bridge import ProcessIntegrationAdapter, ProcessSpec


def context():
    return ActionContext("exec-1", "task-1", "plan-1", 0, "idem-1")


def python_worker(source: str, **kwargs):
    temp = tempfile.TemporaryDirectory()
    script = Path(temp.name) / "worker.py"
    script.write_text(source, encoding="utf-8")
    spec = ProcessSpec((sys.executable, str(script)), **kwargs)
    return temp, spec


class ProcessBridgeTests(unittest.TestCase):
    def test_worker_receives_only_json_contract_and_returns_result(self):
        source = '''import json,sys\nr=json.load(sys.stdin)\nassert r["action_type"] == "mail.send"\nprint(json.dumps({"protocol_version":1,"request_id":r["request_id"],"success":True,"output":{"sent":True}}))\n'''
        temp, spec = python_worker(source)
        self.addCleanup(temp.cleanup)
        handler = ProcessIntegrationAdapter({"mail.send": spec}).handlers()["mail.send"]
        result = handler.execute({"to": "ref-1"}, context())
        self.assertIsInstance(result, ActionResult)
        self.assertTrue(result.success)
        self.assertEqual(result.output, {"sent": True})

    def test_request_size_is_bounded(self):
        temp, spec = python_worker("print('{}')", max_request_bytes=10)
        self.addCleanup(temp.cleanup)
        result = ProcessIntegrationAdapter({"mail.send": spec}).handlers()["mail.send"].execute(
            {"large": "x" * 100}, context()
        )
        self.assertEqual(result.error_code, "PROCESS_BRIDGE_REQUEST_TOO_LARGE")

    def test_response_size_is_bounded(self):
        temp, spec = python_worker("print('x' * 10000)", max_response_bytes=100)
        self.addCleanup(temp.cleanup)
        result = ProcessIntegrationAdapter({"mail.send": spec}).handlers()["mail.send"].execute({}, context())
        self.assertEqual(result.error_code, "PROCESS_BRIDGE_RESPONSE_TOO_LARGE")

    def test_wrong_correlation_is_rejected(self):
        source = '''import json,sys\nr=json.load(sys.stdin)\nprint(json.dumps({"protocol_version":1,"request_id":"wrong","success":True,"output":{}}))\n'''
        temp, spec = python_worker(source)
        self.addCleanup(temp.cleanup)
        result = ProcessIntegrationAdapter({"mail.send": spec}).handlers()["mail.send"].execute({}, context())
        self.assertEqual(result.error_code, "PROCESS_BRIDGE_CORRELATION_MISMATCH")

    def test_protocol_mismatch_is_rejected(self):
        source = '''import json,sys\nr=json.load(sys.stdin)\nprint(json.dumps({"protocol_version":2,"request_id":r["request_id"],"success":True,"output":{}}))\n'''
        temp, spec = python_worker(source)
        self.addCleanup(temp.cleanup)
        result = ProcessIntegrationAdapter({"mail.send": spec}).handlers()["mail.send"].execute({}, context())
        self.assertEqual(result.error_code, "PROCESS_BRIDGE_PROTOCOL_MISMATCH")

    def test_timeout_is_reported(self):
        temp, spec = python_worker("import time\ntime.sleep(2)", timeout_seconds=0.1)
        self.addCleanup(temp.cleanup)
        result = ProcessIntegrationAdapter({"mail.send": spec}).handlers()["mail.send"].execute({}, context())
        self.assertEqual(result.error_code, "PROCESS_BRIDGE_TIMEOUT")

    def test_failed_worker_response_is_preserved_as_failure(self):
        source = '''import json,sys\nr=json.load(sys.stdin)\nprint(json.dumps({"protocol_version":1,"request_id":r["request_id"],"success":False,"error_code":"DENIED","error_message":"not allowed"}))\n'''
        temp, spec = python_worker(source)
        self.addCleanup(temp.cleanup)
        result = ProcessIntegrationAdapter({"mail.send": spec}).handlers()["mail.send"].execute({}, context())
        self.assertFalse(result.success)
        self.assertEqual(result.error_code, "DENIED")

    def test_registered_worker_is_invoked_only_through_dispatcher(self):
        source = '''import json,sys\nr=json.load(sys.stdin)\nprint(json.dumps({"protocol_version":1,"request_id":r["request_id"],"success":True,"output":{"done":True}}))\n'''
        temp, spec = python_worker(source)
        self.addCleanup(temp.cleanup)
        adapter = ProcessIntegrationAdapter({"job.complete": spec})
        definition = IntegrationDefinition(
            integration_id="isolated-worker",
            version="1.0.0",
            description="Isolated worker test",
            action_types=("job.complete",),
        )
        registry = ActionRegistry()
        install_integration(definition, adapter, registry)
        registry.seal()
        dispatcher = ActionDispatcher(registry)
        result = dispatcher.dispatch(
            PlannedAction(
                ordinal=0,
                action_type="job.complete",
                payload={"job_ref": "job-1"},
                evidence_ids=(),
                rationale="Approved test action.",
                required_capabilities=(),
            ),
            context(),
        )
        self.assertTrue(result.success)
        self.assertEqual(result.output, {"done": True})

    def test_n8n_worker_runs_as_separate_process_with_fixed_workflow_mapping(self):
        received = []

        class WebhookHandler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                received.append((self.path, json.loads(body), self.headers.get("Idempotency-Key")))
                encoded = json.dumps({"accepted": True}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)

            def log_message(self, *_args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), WebhookHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        port = server.server_address[1]
        repo_root = Path(__file__).resolve().parents[3]
        n8n_source = repo_root / "integrations" / "n8n-service" / "src"
        env = {
            "PYTHONPATH": str(n8n_source),
            "SOVEREIGN_N8N_API_BASE_URL": f"http://127.0.0.1:{port}/api/v1",
            "SOVEREIGN_N8N_API_KEY": "worker-only-test-secret",
            "SOVEREIGN_N8N_WEBHOOK_BASE_URL": f"http://127.0.0.1:{port}",
            "SOVEREIGN_N8N_WORKFLOWS_JSON": json.dumps([{
                "action_type": "customer.notify",
                "workflow_id": "wf-fixed-by-operator",
                "webhook_path": "webhook/approved",
                "required_input_fields": ["recipient_ref"],
                "required_output_fields": ["accepted"],
            }]),
        }
        spec = ProcessSpec(
            command=(sys.executable, "-m", "sovereign_n8n.worker"),
            timeout_seconds=5,
            env=env,
        )
        handler = ProcessIntegrationAdapter({"customer.notify": spec}).handlers()["customer.notify"]
        result = handler.execute({"recipient_ref": "contact-7"}, context())
        self.assertTrue(result.success, result.error_message)
        self.assertEqual(result.output, {"accepted": True})
        self.assertEqual(received, [
            ("/webhook/approved", {"recipient_ref": "contact-7"}, "idem-1")
        ])

    def test_invalid_configuration_rejected(self):
        with self.assertRaises(ValueError):
            ProcessSpec(("python", "-c", "pass"), timeout_seconds=0)
        with self.assertRaises(ValueError):
            ProcessSpec(("python",), env={"BAD=KEY": "x"})
        with self.assertRaises(ValueError):
            ProcessIntegrationAdapter({})


if __name__ == "__main__":
    unittest.main()

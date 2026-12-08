import json, os, unittest
from unittest.mock import patch
from sovereign_chatwoot.worker import handle, ChatwootRequestError

class FakeClient:
    calls=[]
    def __init__(self, config): pass
    def list_conversations(self, **kw): self.calls.append(("list", kw)); return {"data": []}
    def get_conversation(self, cid): self.calls.append(("get", cid)); return {"id": cid}
    def create_message(self, cid, content, *, private=False): self.calls.append(("message", cid, content, private)); return {"id": 9}
    def list_inboxes(self): return []
    def search_contacts(self, q): return []

class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{"SOVEREIGN_CHATWOOT_BASE_URL":"https://cw.example","SOVEREIGN_CHATWOOT_ACCOUNT_ID":"4","SOVEREIGN_CHATWOOT_API_TOKEN":"secret","SOVEREIGN_CHATWOOT_ACTIONS_JSON":json.dumps([{"action_type":"support.reply","operation":"create_message","required_fields":["conversation_id","content"]}])})
        self.env.start(); self.addCleanup(self.env.stop); FakeClient.calls=[]
    @patch("sovereign_chatwoot.worker.ChatwootClient", FakeClient)
    def test_operator_action_maps_to_fixed_operation(self):
        r=handle({"protocol_version":1,"request_id":"e:0","action_type":"support.reply","payload":{"conversation_id":"12","content":"Hello"},"context":{"execution_id":"e","task_id":"t","plan_id":"p","action_ordinal":0,"idempotency_key":"e:0"}})
        self.assertTrue(r["success"]); self.assertTrue(r["output"]["untrusted"]); self.assertEqual(FakeClient.calls[0][0],"message")
    @patch("sovereign_chatwoot.worker.ChatwootClient", FakeClient)
    def test_unlisted_action_rejected_before_client(self):
        req={"protocol_version":1,"request_id":"e:0","action_type":"arbitrary","payload":{},"context":{"execution_id":"e","task_id":"t","plan_id":"p","action_ordinal":0,"idempotency_key":"e:0"}}
        with self.assertRaises(ChatwootRequestError): handle(req)
        self.assertEqual(FakeClient.calls,[])
    def test_caller_cannot_supply_endpoint_or_operation(self):
        req={"protocol_version":1,"request_id":"e:0","action_type":"support.reply","payload":{"conversation_id":"12","content":"x","url":"https://evil"},"context":{"execution_id":"e","task_id":"t","plan_id":"p","action_ordinal":0,"idempotency_key":"e:0"}}
        with self.assertRaisesRegex(ChatwootRequestError,"fields"): handle(req)
if __name__ == "__main__": unittest.main()

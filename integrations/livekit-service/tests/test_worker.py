import json, os, unittest
from unittest.mock import patch
from sovereign_livekit.worker import handle, LiveKitRequestError
class FakeClient:
    calls=[]
    def __init__(self, config): pass
    def create_room(self,*a,**kw): self.calls.append((a,kw)); return {"name":a[0]}
class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{"SOVEREIGN_LIVEKIT_URL":"https://lk.example","SOVEREIGN_LIVEKIT_API_KEY":"key","SOVEREIGN_LIVEKIT_API_SECRET":"secret","SOVEREIGN_LIVEKIT_ACTIONS_JSON":json.dumps([{"action_type":"voice.room.create","operation":"create_room","required_fields":["name"]}])})
        self.env.start(); self.addCleanup(self.env.stop); FakeClient.calls=[]
    @patch("sovereign_livekit.worker.LiveKitClient",FakeClient)
    def test_allowlisted_room_operation(self):
        r=handle({"protocol_version":1,"request_id":"e:0","action_type":"voice.room.create","payload":{"name":"demo"},"context":{"execution_id":"e","task_id":"t","plan_id":"p","action_ordinal":0,"idempotency_key":"e:0"}})
        self.assertTrue(r["success"]); self.assertTrue(r["output"]["untrusted"]); self.assertEqual(FakeClient.calls[0][0][0],"demo")
    @patch("sovereign_livekit.worker.LiveKitClient",FakeClient)
    def test_unlisted_action_rejected(self):
        req={"protocol_version":1,"request_id":"e:0","action_type":"arbitrary","payload":{},"context":{"execution_id":"e","task_id":"t","plan_id":"p","action_ordinal":0,"idempotency_key":"e:0"}}
        with self.assertRaises(LiveKitRequestError): handle(req)
        self.assertEqual(FakeClient.calls,[])
    def test_caller_cannot_override_service_method(self):
        req={"protocol_version":1,"request_id":"e:0","action_type":"voice.room.create","payload":{"name":"demo","method":"evil"},"context":{"execution_id":"e","task_id":"t","plan_id":"p","action_ordinal":0,"idempotency_key":"e:0"}}
        with self.assertRaisesRegex(LiveKitRequestError,"fields"): handle(req)
if __name__=="__main__": unittest.main()

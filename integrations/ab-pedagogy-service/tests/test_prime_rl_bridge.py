import pytest
from sovereign_ab_pedagogy.contracts import Provenance
from sovereign_ab_pedagogy.prime_rl_bridge import *
def prov(): return Provenance("d","ctx","sha256:abc")
def cert(): return {"verified":True,"score":.9,"threshold":.9,"certificate_id":"c","domain_id":"d","context_id":"ctx","context_hash":"sha256:abc"}
def test_axis1_and_closed_book():
 p=axis1_curriculum({"unit_id":"u"},{"axis_state":"axis_1_ausbildung","permitted":True,"step_index":2},prov())
 assert p["sampling"]["temperature"]<=.2 and p["provenance"]["context_hash"]=="sha256:abc"
 e=closed_book_eval("u",{},prov());assert not e["context_policy"]["hints"] and not e["context_policy"]["external_context"]
def test_gate_fail_closed():
 with pytest.raises(PermissionError): axis2_rollout({"axis_state":"axis_2_bildung"},prov())
def test_gate_verified():
 g={"axis_state":"axis_2_bildung","certificate":cert()}
 assert axis2_rollout(g,prov())["rollout"]["multi_turn"]
def test_provenance_mismatch_fails_closed():
 with pytest.raises(PermissionError): axis2_rollout({"axis_state":"axis_2_bildung","certificate":cert()},Provenance("d","other","sha256:abc"))

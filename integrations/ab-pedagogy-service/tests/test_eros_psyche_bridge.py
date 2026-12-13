import pytest
from dataclasses import dataclass
from sovereign_ab_pedagogy.contracts import Provenance
from sovereign_ab_pedagogy.eros_psyche_bridge import *
def prov(): return Provenance("d","ctx","sha256:abc")
def gate(): return {"axis_state":"axis_2_bildung","certificate":{"verified":True,"score":.9,"threshold":.9,"certificate_id":"c","domain_id":"d","context_id":"ctx","context_hash":"sha256:abc"}}
def test_provenance_and_human_default():
 p=prov(); proposal=show_call_to_continuous_improvement([{"expected":1,"observed":2,"verified":True}],p)
 assert proposal.provenance.context_hash=="sha256:abc" and proposal.payload["domain"]=="continuous_improvement"
 out=bildung_to_new_proposition({"idea":"x"},gate(),p);assert out.execution_mode=="human" and out.status=="pending_review" and out.payload["domain"]=="new_proposition"
def test_bad_provenance_and_gate_fail_closed():
 with pytest.raises(ValueError): Provenance("d","", "h")
 with pytest.raises(PermissionError): bildung_to_new_proposition({}, {"axis_state":"axis_2_bildung"},prov())
def test_autonomous_requires_actual_host_permit():
 @dataclass(frozen=True)
 class HostPermit:
  authorized:bool=True; autonomous_learning:bool=True; domain_id:str="d"; context_id:str="ctx"; context_hash:str="sha256:abc"; permit_id:str="engine-permit-1"
 out=bildung_to_new_proposition({},gate(),prov(),HostPermit());assert out.execution_mode=="autonomous" and out.status=="pending_review"
def test_unverified_show_call_rejected():
 with pytest.raises(ValueError): show_call_to_continuous_improvement([{"expected":1,"observed":2}],prov())
def test_permit_provenance_mismatch_rejected():
 @dataclass(frozen=True)
 class HostPermit:
  authorized:bool=True; autonomous_learning:bool=True; domain_id:str="d"; context_id:str="wrong"; context_hash:str="sha256:abc"; permit_id:str="engine-permit-1"
 with pytest.raises(PermissionError): bildung_to_new_proposition({},gate(),prov(),HostPermit())

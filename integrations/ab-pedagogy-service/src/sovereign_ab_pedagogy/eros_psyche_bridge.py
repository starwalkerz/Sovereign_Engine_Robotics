from __future__ import annotations
from typing import Any, Mapping
from .contracts import EnginePermitLike, Proposal, Provenance, require_verified_mastery

def show_call_to_continuous_improvement(error_diffs:list[Mapping[str,Any]],provenance:Provenance)->Proposal:
    if not error_diffs or any(item.get("verified") is not True for item in error_diffs):
        raise ValueError("verified error evidence required")
    return Proposal("continuous_improvement",{
        "domain":"continuous_improvement", "scope_mode":"synthesis",
        "execution_mode":"human", "status":"pending_review",
        "evidence":[dict(x) for x in error_diffs],
        "provenance":{"domain_id":provenance.domain_id,"context_id":provenance.context_id,"context_hash":provenance.context_hash}
    },provenance)

def bildung_to_new_proposition(synthesis:Mapping[str,Any],gate_state:Mapping[str,Any],provenance:Provenance,permit:EnginePermitLike|None=None)->Proposal:
    cert=require_verified_mastery(gate_state)
    if gate_state.get("axis_state")!="axis_2_bildung": raise PermissionError("Axis 2 not unlocked")
    for key in ("domain_id","context_id","context_hash"):
        if cert.get(key) != getattr(provenance,key): raise PermissionError(f"mastery certificate {key} provenance mismatch")
    autonomous = bool(permit is not None and getattr(permit,"authorized",False) is True and getattr(permit,"autonomous_learning",False) is True)
    if permit is not None and getattr(permit,"authorized",False) is True:
        for key in ("domain_id","context_id","context_hash"):
            if getattr(permit,key,None) != getattr(provenance,key): raise PermissionError(f"EnginePermit {key} provenance mismatch")
        if not getattr(permit,"permit_id","").strip(): raise PermissionError("host EnginePermit identifier required")
    execution="autonomous" if autonomous else "human"
    return Proposal("new_proposition",{
        "domain":"new_proposition", "scope_mode":"synthesis", "execution_mode":execution,
        "status":"pending_review", "synthesis":dict(synthesis),
        "mastery_certificate_id":cert["certificate_id"],
        "provenance":{"domain_id":provenance.domain_id,"context_id":provenance.context_id,"context_hash":provenance.context_hash}
    },provenance,execution,"pending_review")

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Mapping, Protocol
from types import MappingProxyType

@dataclass(frozen=True,slots=True)
class Provenance:
    domain_id:str
    context_id:str
    context_hash:str
    def __post_init__(self):
        if not all(isinstance(x,str) and x.strip() for x in (self.domain_id,self.context_id,self.context_hash)): raise ValueError("complete provenance required")

@dataclass(frozen=True,slots=True)
class Proposal:
    proposal_type:str
    payload:Mapping[str,Any]
    provenance:Provenance
    execution_mode:str="human"
    status:str="pending_review"
    def __post_init__(self):
        object.__setattr__(self, "payload", MappingProxyType(dict(self.payload)))
        if self.execution_mode not in {"human","autonomous"}: raise ValueError("invalid execution_mode")
        if self.execution_mode=="autonomous" and self.status!="pending_review": raise ValueError("autonomous proposal must remain reviewable")

class EnginePermitLike(Protocol):
    """Duck-typed projection of the host-issued Eros/Psyche EnginePermit."""
    authorized: bool
    autonomous_learning: bool
    domain_id: str
    context_id: str
    context_hash: str
    permit_id: str


def require_verified_mastery(state:Mapping[str,Any])->Mapping[str,Any]:
    cert=state.get("certificate") if isinstance(state,Mapping) else None
    if not isinstance(cert,Mapping) or cert.get("verified") is not True: raise PermissionError("verified mastery certificate missing")
    try: score=float(cert["score"]); threshold=float(cert["threshold"])
    except (KeyError,TypeError,ValueError) as exc: raise PermissionError("invalid mastery evidence") from exc
    if not 0.85<=threshold<=0.90 or score<threshold or not cert.get("certificate_id"): raise PermissionError("mastery evidence below threshold or malformed")
    return cert

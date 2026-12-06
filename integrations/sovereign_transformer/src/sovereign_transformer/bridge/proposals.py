"""Immutable candidate facts with explicit provenance and deterministic gates."""
from __future__ import annotations
from dataclasses import dataclass
import math
from typing import Tuple

@dataclass(frozen=True)
class TransformerProposal:
    predicate: str
    args: Tuple[str, ...]
    confidence: float
    source_model: str
    attention_trace: Tuple[Tuple[str, str, float], ...]
    monotonic_ts: float
    provenance: Tuple[Tuple[str, str], ...] = ()

    def __post_init__(self):
        if not self.predicate or not self.source_model: raise ValueError("predicate and source_model are required")
        if not all(isinstance(x,str) and x for x in self.args): raise ValueError("args must be non-empty strings")
        if not math.isfinite(self.confidence) or not 0.0 <= self.confidence <= 1.0: raise ValueError("confidence must be finite and in [0,1]")
        if not math.isfinite(self.monotonic_ts): raise ValueError("monotonic_ts must be finite")
        for left,right,weight in self.attention_trace:
            if not left or not right or not math.isfinite(weight): raise ValueError("invalid attention trace")

    def as_atom(self): return (self.predicate, self.args)

def validate_proposal(proposal, arities=None, known_entities=None, existing_facts=()):
    """Return (accepted, reason); no ontology or kernel state is mutated."""
    if arities is not None and proposal.predicate in arities and len(proposal.args)!=arities[proposal.predicate]:
        return False,"arity_mismatch"
    if known_entities is not None and any(arg not in known_entities for arg in proposal.args):
        return False,"unknown_entity"
    facts=set(existing_facts)
    if (proposal.predicate,proposal.args) in facts: return False,"duplicate_fact"
    # Explicitly declared exclusive predicates may be represented as (predicate, args).
    for pred,args in facts:
        if args==proposal.args and pred==f"not_{proposal.predicate}": return False,"contradiction"
    return True,"accepted"

def accept_proposals(proposals, threshold=0.7, arities=None, known_entities=None, existing_facts=()):
    if not 0 <= threshold <= 1: raise ValueError("threshold must be in [0,1]")
    accepted=[]; rejected=[]; facts=set(existing_facts)
    for proposal in proposals:
        if proposal.confidence < threshold: rejected.append((proposal,"below_threshold")); continue
        ok,reason=validate_proposal(proposal,arities,known_entities,facts)
        if ok: accepted.append(proposal); facts.add(proposal.as_atom())
        else: rejected.append((proposal,reason))
    return accepted,rejected

def to_atom_tuples(proposals, threshold=0.7, **validation):
    accepted,rejected=accept_proposals(proposals,threshold,**validation)
    return [p.as_atom() for p in accepted],rejected

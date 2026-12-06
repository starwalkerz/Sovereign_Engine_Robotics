"""Read-only temporal bridge for pre/action/post observations."""
from __future__ import annotations
from dataclasses import dataclass
import math
from typing import Tuple
from .proposals import TransformerProposal

@dataclass(frozen=True)
class AuthorizedActionEvent:
    action_id: str
    action: str
    authorized_by: str
    monotonic_ts: float
    def __post_init__(self):
        if not self.action_id or not self.action or not self.authorized_by: raise ValueError("action event identity fields required")
        if not math.isfinite(self.monotonic_ts): raise ValueError("monotonic timestamp must be finite")

@dataclass(frozen=True)
class CausalVerificationRecord:
    status: str
    pre_facts: Tuple[tuple, ...]
    action_event: AuthorizedActionEvent
    post_facts: Tuple[tuple, ...]
    expected_effects: Tuple[tuple, ...]
    monotonic_window: Tuple[float,float,float]
    explanation: str

def verify_causal_transition(pre_state, action_event, post_state, expected_effects=()):
    pre=tuple(p.as_atom() for p in pre_state); post=tuple(p.as_atom() for p in post_state)
    if not pre_state or not post_state:
        return CausalVerificationRecord("inconclusive",pre,action_event,post,tuple(expected_effects),
            (pre_state[-1].monotonic_ts if pre_state else float("nan"),action_event.monotonic_ts,post_state[0].monotonic_ts if post_state else float("nan")),"missing pre-state or post-state observations")
    t1=max(p.monotonic_ts for p in pre_state); t2=action_event.monotonic_ts; t3=min(p.monotonic_ts for p in post_state)
    if not (t1 < t2 < t3):
        return CausalVerificationRecord("inconclusive",pre,action_event,post,tuple(expected_effects),(t1,t2,t3),"timestamps are not strictly ordered")
    post_set=set(post); expected=tuple(expected_effects)
    if expected and all(effect in post_set for effect in expected): status="verified"; explanation="all declared expected effects were observed after the authorized action"
    elif expected and any((f"not_{effect[0]}",effect[1]) in post_set for effect in expected): status="violated"; explanation="an explicit negation of an expected effect was observed"
    else: status="inconclusive"; explanation="post-state does not establish or explicitly negate the expected effects"
    return CausalVerificationRecord(status,pre,action_event,post,expected,(t1,t2,t3),explanation)

class CausalObservationBridge:
    """Stateless verification facade; caller supplies all observations and timestamps."""
    def verify(self, pre_state, action_event, post_state, expected_effects=()):
        return verify_causal_transition(pre_state,action_event,post_state,expected_effects)

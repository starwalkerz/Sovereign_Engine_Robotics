"""Deterministic FSM compilation and decoding masks."""
from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class Transition:
    source: str
    symbol: str
    target: str

class OntologyFSM:
    def __init__(self, transitions, start_state="start", accepting_states=()):
        self.start_state=start_state; self.accepting_states=frozenset(accepting_states)
        table={}
        for item in transitions:
            t=item if isinstance(item,Transition) else Transition(*item)
            key=(t.source,t.symbol)
            if key in table and table[key]!=t.target: raise ValueError(f"non-deterministic transition: {key}")
            table[key]=t.target
        self.transitions=table
        self.alphabet=tuple(sorted({symbol for _,symbol in table}))

    def next_state(self,state,symbol): return self.transitions.get((state,symbol))
    def valid_symbols(self,state): return tuple(symbol for (src,symbol),dst in sorted(self.transitions.items()) if src==state)
    def logit_mask(self,state,vocabulary):
        allowed=set(self.valid_symbols(state))
        return [token in allowed for token in vocabulary]
    def advance(self,state,symbol):
        nxt=self.next_state(state,symbol)
        if nxt is None: raise ValueError(f"illegal transition {state!r} --{symbol!r}-->")
        return nxt
    def accepts(self,state): return state in self.accepting_states

    @classmethod
    def from_ontology(cls, predicates, entity_types, transitions, start_state="start", accepting_states=()):
        """Compile explicit allowed symbols; inputs are policy data, not inferred facts."""
        allowed=set(predicates)|set(entity_types)
        normalized=[]
        for source,symbol,target in transitions:
            if symbol not in allowed: raise ValueError(f"transition symbol {symbol!r} is not declared")
            normalized.append((source,symbol,target))
        return cls(normalized,start_state,accepting_states)

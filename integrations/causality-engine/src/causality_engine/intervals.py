
"""Causal intervals and interval cardinality."""

from dataclasses import dataclass

from .poset import CausalPoset


@dataclass(frozen=True)
class CausalInterval:
    past: str
    future: str
    elements: frozenset[str]

    @property
    def cardinality(self):
        return len(self.elements)


def interval(poset: CausalPoset, past: str, future: str):
    if not poset.reachable(past, future):
        raise ValueError("Endpoints are not causally ordered")

    elements = frozenset(
        node for node in poset.events
        if poset.reachable(past, node)
        and poset.reachable(node, future)
        and node not in (past, future)
    )

    return CausalInterval(past, future, elements)


def interval_cardinality(poset, past, future):
    return interval(poset, past, future).cardinality

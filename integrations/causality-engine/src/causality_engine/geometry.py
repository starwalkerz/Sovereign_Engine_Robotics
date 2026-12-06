
"""Structural geometry of causal partial orders."""

from dataclasses import dataclass

from .poset import CausalPoset


@dataclass(frozen=True)
class GeometryProfile:
    event_id: str
    past_depth: int
    future_depth: int
    local_connectivity: int
    interval_density: float


def profile(poset: CausalPoset, event_id: str):
    past = poset.ancestors(event_id)
    future = poset.descendants(event_id)

    neighbourhood = past | future
    possible = len(neighbourhood) * (len(neighbourhood) - 1)

    actual = sum(
        1 for a in neighbourhood
        for b in neighbourhood
        if a != b and poset.reachable(a, b)
    )

    density = actual / possible if possible else 0.0

    return GeometryProfile(
        event_id=event_id,
        past_depth=len(past),
        future_depth=len(future),
        local_connectivity=len(poset.predecessors(event_id))
            + len(poset.successors(event_id)),
        interval_density=density,
    )


def structural_asymmetry(poset, event_id):
    p = profile(poset, event_id)
    return p.future_depth - p.past_depth


"""Structural regime diagnostics."""

from dataclasses import dataclass

from .poset import CausalPoset


@dataclass(frozen=True)
class RegimeObservation:
    event_id: str
    connectivity: int
    regime: str


def analyse_regimes(poset: CausalPoset, threshold=1):
    if threshold < 0:
        raise ValueError("threshold cannot be negative")

    observations = []

    for event_id in poset.topological_order():
        connectivity = (
            len(poset.predecessors(event_id))
            + len(poset.successors(event_id))
        )

        if connectivity <= threshold:
            regime = "sparse"
        elif connectivity <= threshold * 2:
            regime = "intermediate"
        else:
            regime = "dense"

        observations.append(RegimeObservation(
            event_id=event_id,
            connectivity=connectivity,
            regime=regime,
        ))

    return tuple(observations)

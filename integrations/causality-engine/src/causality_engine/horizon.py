
"""Causal horizon diagnostics."""

from dataclasses import dataclass

from .poset import CausalPoset


@dataclass(frozen=True)
class HorizonObservation:
    event_id: str
    future_reach: int
    past_reach: int
    isolated: bool
    boundary_candidate: bool


class HorizonDetector:
    def __init__(self, minimum_difference=2):
        if minimum_difference < 0:
            raise ValueError("minimum_difference cannot be negative")
        self.minimum_difference = minimum_difference

    def analyse(self, poset: CausalPoset):
        results = []

        for event_id in poset.events:
            past = len(poset.ancestors(event_id))
            future = len(poset.descendants(event_id))

            isolated = past == 0 and future == 0

            results.append(HorizonObservation(
                event_id=event_id,
                future_reach=future,
                past_reach=past,
                isolated=isolated,
                boundary_candidate=(
                    abs(future - past) >= self.minimum_difference
                ),
            ))

        return tuple(results)

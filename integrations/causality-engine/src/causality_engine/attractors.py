
"""Causal attractor candidates."""

from dataclasses import dataclass

from .poset import CausalPoset


@dataclass(frozen=True)
class AttractorCandidate:
    event_id: str
    downstream_count: int
    downstream_measure: float
    score: float


class CausalAttractor:
    def analyse(self, poset: CausalPoset):
        results = []

        for event_id in poset.events:
            descendants = poset.descendants(event_id)

            count = len(descendants)
            measure = sum(
                poset.events[node].measure
                for node in descendants
            )

            score = count + measure

            results.append(AttractorCandidate(
                event_id=event_id,
                downstream_count=count,
                downstream_measure=measure,
                score=score,
            ))

        return tuple(sorted(
            results,
            key=lambda item: item.score,
            reverse=True,
        ))

    def strongest(self, poset):
        results = self.analyse(poset)
        return results[0] if results else None

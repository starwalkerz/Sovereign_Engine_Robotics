
"""Structural causal bottleneck detection."""

from dataclasses import dataclass

from .poset import CausalPoset


@dataclass(frozen=True)
class Bottleneck:
    event_id: str
    disconnected_pairs: int


class BottleneckScanner:
    def analyse(self, poset: CausalPoset):
        baseline = {
            (a, b)
            for a in poset.events
            for b in poset.events
            if a != b and poset.reachable(a, b)
        }

        results = []

        for removed in poset.events:
            remaining = CausalPoset()

            for event_id, event in poset.events.items():
                if event_id != removed:
                    remaining.add_event(event)

            for source, targets in poset.edges.items():
                if source == removed:
                    continue

                for target in targets:
                    if target != removed:
                        remaining.add_relation(source, target)

            disconnected = sum(
                1 for source, target in baseline
                if removed not in (source, target)
                and not remaining.reachable(source, target)
            )

            if disconnected:
                results.append(Bottleneck(
                    event_id=removed,
                    disconnected_pairs=disconnected,
                ))

        return tuple(sorted(
            results,
            key=lambda item: item.disconnected_pairs,
            reverse=True,
        ))

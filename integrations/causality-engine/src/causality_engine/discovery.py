
"""Conservative causal hypothesis generation."""

from .relations import (
    CausalRelation,
    RelationType,
    EpistemicStatus,
)


class CausalDiscovery:
    def discover(self, poset, evidence_predicate):
        hypotheses = []

        for source, event_a in poset.events.items():
            for target, event_b in poset.events.items():
                if source == target:
                    continue

                if not poset.reachable(source, target):
                    continue

                evidence = evidence_predicate(event_a, event_b)

                if not evidence:
                    continue

                hypotheses.append(CausalRelation(
                    source=source,
                    target=target,
                    relation_type=RelationType.CAUSAL_HYPOTHESIS,
                    status=EpistemicStatus.CANDIDATE,
                    evidence=tuple(evidence),
                ))

        return tuple(hypotheses)

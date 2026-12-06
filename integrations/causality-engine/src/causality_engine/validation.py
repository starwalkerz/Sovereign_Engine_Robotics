
"""Validation of causal relationships."""

from dataclasses import dataclass

from .relations import EpistemicStatus


@dataclass(frozen=True)
class ValidationResult:
    relation: object
    accepted: bool
    reasons: tuple[str, ...]


def validate_relation(poset, relation):
    reasons = []

    if relation.source not in poset.events:
        reasons.append("Unknown source event")

    if relation.target not in poset.events:
        reasons.append("Unknown target event")

    if reasons:
        return ValidationResult(relation, False, tuple(reasons))

    if not poset.reachable(relation.source, relation.target):
        reasons.append("No established partial-order path")

    if not relation.evidence:
        reasons.append("No supporting evidence supplied")

    accepted = not reasons

    return ValidationResult(
        relation=relation,
        accepted=accepted,
        reasons=tuple(reasons),
    )


def update_status(relation, status):
    from dataclasses import replace
    return replace(relation, status=EpistemicStatus(status))

"""Deterministic validation helpers for facts and derivation records."""
from __future__ import annotations
from dataclasses import dataclass
from .core import Fact

@dataclass(frozen=True)
class ValidationIssue:
    code: str
    message: str
    facts: tuple[Fact, ...] = ()

@dataclass(frozen=True)
class ValidationReport:
    valid: bool
    issues: tuple[ValidationIssue, ...]


def validate_fact_set(facts) -> ValidationReport:
    """Detect explicit positive/negative assertion pairs using `not:<predicate>`.

    This is explicit contradiction detection, not a complete OWL consistency check.
    Unknown facts remain unknown; absence is never interpreted as negation.
    """
    indexed = set(facts)
    issues = []
    for fact in sorted(indexed, key=lambda item: (item.predicate, repr(item.arguments))):
        if fact.predicate.startswith("not:"):
            positive = Fact(fact.predicate[4:], fact.arguments)
        else:
            positive = Fact("not:" + fact.predicate, fact.arguments)
        if positive in indexed and fact.predicate < positive.predicate:
            issues.append(ValidationIssue("explicit_contradiction", f"Both {fact.predicate}{fact.arguments!r} and its explicit negation are asserted.", (fact, positive)))
    return ValidationReport(not issues, tuple(issues))

"""Supervisory evaluation of reasoning quality and convergence."""
from __future__ import annotations
from dataclasses import dataclass
from .reasoning import ReasoningResult

@dataclass(frozen=True)
class MetaAssessment:
    converged: bool
    iterations: int
    derived_count: int
    duplicate_derivations: int
    warnings: tuple[str, ...]
    recommendation: str

class MetaReasoner:
    def assess(self, result: ReasoningResult) -> MetaAssessment:
        warnings = []
        if not result.converged: warnings.append("Reasoning reached its iteration limit before a fixpoint.")
        if result.iterations == 0 and not result.added_facts: warnings.append("No new entailments were produced; this may be a stable state or an incomplete rule set.")
        conclusions = [d.conclusion for d in result.derivations]
        duplicates = len(conclusions) - len(set(conclusions))
        if duplicates: warnings.append("Multiple derivation paths exist for one or more conclusions.")
        recommendation = "accept_fixpoint" if result.converged else "review_rule_set_or_raise_iteration_budget"
        return MetaAssessment(result.converged, result.iterations, len(result.added_facts), duplicates, tuple(warnings), recommendation)

"""Reasoning cycle orchestration over the deterministic rule engine."""
from __future__ import annotations
from dataclasses import dataclass
from .core import ClosureResult, Fact, RuleEngine
from .ontology import Ontology

@dataclass(frozen=True)
class ReasoningResult:
    facts: frozenset[Fact]
    derivations: tuple
    iterations: int
    converged: bool
    added_facts: tuple[Fact, ...]

class ReasoningEngine:
    def __init__(self, max_iterations: int = 1000): self.max_iterations = max_iterations
    def run(self, ontology: Ontology, additional_facts=()) -> ReasoningResult:
        initial = set(ontology.facts) | set(additional_facts)
        result: ClosureResult = RuleEngine(ontology.rules, self.max_iterations).closure(initial)
        added = tuple(sorted((f for f in result.facts if f not in initial), key=repr))
        return ReasoningResult(result.facts, result.derivations, result.iterations, result.converged, added)

"""Synchronous twin-cycle runtime; scheduling remains with the host Kairos."""
from __future__ import annotations
from dataclasses import dataclass
from .ontology import Ontology
from .reasoning import ReasoningEngine, ReasoningResult
from .meta_reasoning import MetaReasoner, MetaAssessment
from .validation import validate_fact_set

@dataclass(frozen=True)
class RuntimeConfig:
    max_iterations: int = 1000

@dataclass(frozen=True)
class RuntimeReport:
    reasoning: ReasoningResult
    meta: MetaAssessment

class TwinCycleRuntime:
    def __init__(self, config: RuntimeConfig = RuntimeConfig()):
        self.reasoner = ReasoningEngine(config.max_iterations)
        self.meta_reasoner = MetaReasoner()
    def step(self, ontology: Ontology, additional_facts=()) -> RuntimeReport:
        reasoning = self.reasoner.run(ontology, additional_facts)
        assessment = self.meta_reasoner.assess(reasoning)
        validation = validate_fact_set(reasoning.facts)
        if not validation.valid:
            assessment = MetaAssessment(assessment.converged, assessment.iterations, assessment.derived_count, assessment.duplicate_derivations, assessment.warnings + tuple(issue.message for issue in validation.issues), "review_explicit_contradictions")
        return RuntimeReport(reasoning, assessment)

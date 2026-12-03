"""Portable, deterministic ontology and twin-cycle reasoning subsystem."""
from .core import Fact, Rule, RuleEngine, Derivation, TruthValue
from .expressions import ClassExpression, NamedClass, Intersection, Union, Complement, Exists, ForAll
from .ontology import Ontology, OntologyManager
from .reasoning import ReasoningEngine, ReasoningResult
from .meta_reasoning import MetaReasoner, MetaAssessment
from .runtime import TwinCycleRuntime, RuntimeConfig, RuntimeReport
from .validation import ValidationIssue, ValidationReport, validate_fact_set
from .llm import OntologyProposal, ProposalResult

__all__ = [
    "Fact", "Rule", "RuleEngine", "Derivation", "TruthValue",
    "ClassExpression", "NamedClass", "Intersection", "Union", "Complement", "Exists", "ForAll",
    "Ontology", "OntologyManager", "ReasoningEngine", "ReasoningResult",
    "MetaReasoner", "MetaAssessment", "TwinCycleRuntime", "RuntimeConfig", "RuntimeReport",
    "ValidationIssue", "ValidationReport", "validate_fact_set",
    "OntologyProposal", "ProposalResult",
]

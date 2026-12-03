"""Dependency-free ontology model and optional semantic-web adapters."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
from .core import Fact, Rule

@dataclass
class Ontology:
    iri: str
    facts: set[Fact] = field(default_factory=set)
    rules: list[Rule] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self) -> None:
        if not self.iri: raise ValueError("ontology IRI must not be empty")
    def add_fact(self, predicate: str, *arguments: str | int | float | bool, source: str = "asserted") -> Fact:
        fact = Fact(predicate, tuple(arguments), source)
        self.facts.add(fact)
        return fact
    def add_rule(self, rule: Rule) -> None:
        if any(existing.name == rule.name for existing in self.rules):
            raise ValueError(f"duplicate rule name: {rule.name}")
        self.rules.append(rule)

class OntologyManager:
    def __init__(self): self._ontologies: dict[str, Ontology] = {}
    def register(self, ontology: Ontology) -> None:
        if ontology.iri in self._ontologies: raise ValueError(f"ontology already registered: {ontology.iri}")
        self._ontologies[ontology.iri] = ontology
    def get(self, iri: str) -> Ontology: return self._ontologies[iri]
    def all(self) -> tuple[Ontology, ...]: return tuple(self._ontologies[k] for k in sorted(self._ontologies))

class RDFLibAdapter:
    """Optional RDFLib bridge. Imports RDFLib only when instantiated."""
    def to_graph(self, ontology: Ontology):
        try:
            from rdflib import Graph, Literal, Namespace, URIRef
        except ImportError as exc:
            raise RuntimeError("Install sovereign-reasoning[ontology] to use RDFLib") from exc
        graph = Graph()
        ns = Namespace(ontology.iri.rstrip("#") + "#")
        for fact in ontology.facts:
            subject = URIRef(str(fact.arguments[0])) if fact.arguments else ns[f"fact-{len(graph)}"]
            predicate = ns[fact.predicate]
            obj = fact.arguments[1] if len(fact.arguments) > 1 else True
            graph.add((subject, predicate, URIRef(str(obj)) if isinstance(obj, str) and ":" in obj else Literal(obj)))
        return graph

class OWLAPYAdapter:
    """Optional OWLAPY interoperability probe; never imports LGPL Owlready2."""
    def availability(self) -> bool:
        try:
            import owlapy  # noqa: F401
        except ImportError:
            return False
        return True

"""Treat model output as untrusted proposals, never as ontology authority."""
from __future__ import annotations
from dataclasses import dataclass
from ..core import Fact, Rule
from ..ontology import Ontology

@dataclass(frozen=True)
class ProposalResult:
    accepted: bool
    added_facts: tuple[Fact, ...]
    added_rules: tuple[str, ...]
    message: str

@dataclass(frozen=True)
class OntologyProposal:
    facts: tuple[Fact, ...] = ()
    rules: tuple[Rule, ...] = ()
    provenance: str = "llm-proposal"

    def validate(self, ontology: Ontology) -> tuple[str, ...]:
        issues: list[str] = []
        existing_names = {rule.name for rule in ontology.rules}
        proposed_names: set[str] = set()
        for rule in self.rules:
            if rule.name in existing_names or rule.name in proposed_names:
                issues.append(f"duplicate rule name: {rule.name}")
            proposed_names.add(rule.name)
        for fact in self.facts:
            if not fact.predicate:
                issues.append("fact predicate must not be empty")
        return tuple(issues)

    def apply(self, ontology: Ontology, *, approved: bool = False) -> ProposalResult:
        if not approved:
            return ProposalResult(False, (), (), "Proposal not applied: explicit approval is required.")
        issues = self.validate(ontology)
        if issues:
            return ProposalResult(False, (), (), "Proposal rejected: " + "; ".join(issues))
        added_facts = []
        for fact in self.facts:
            committed = Fact(fact.predicate, fact.arguments, source=self.provenance)
            if committed not in ontology.facts:
                ontology.facts.add(committed)
                added_facts.append(committed)
        for rule in self.rules:
            ontology.add_rule(rule)
        return ProposalResult(True, tuple(added_facts), tuple(rule.name for rule in self.rules), "Approved proposal applied.")

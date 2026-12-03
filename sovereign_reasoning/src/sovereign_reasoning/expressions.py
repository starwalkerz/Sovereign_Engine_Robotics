"""Finite-interpretation evaluation for a useful OWL class-expression subset.

The caller must supply an explicit domain. Universal restrictions are evaluated
with vacuous truth, as in standard set semantics. This module does not claim
open-world OWL entailment or complete OWL 2 DL support.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol, Hashable

Individual = Hashable
class Interpretation(Protocol):
    domain: set[Individual]
    classes: dict[str, set[Individual]]
    properties: dict[str, set[tuple[Individual, Individual]]]

class ClassExpression(Protocol):
    def evaluate(self, interpretation: Interpretation) -> set[Individual]: ...

@dataclass(frozen=True)
class NamedClass:
    name: str
    def evaluate(self, interpretation: Interpretation) -> set[Individual]:
        return set(interpretation.classes.get(self.name, set())) & set(interpretation.domain)

@dataclass(frozen=True)
class Intersection:
    operands: tuple[ClassExpression, ...]
    def evaluate(self, interpretation: Interpretation) -> set[Individual]:
        if not self.operands: return set(interpretation.domain)
        result = self.operands[0].evaluate(interpretation)
        for operand in self.operands[1:]: result &= operand.evaluate(interpretation)
        return result

@dataclass(frozen=True)
class Union:
    operands: tuple[ClassExpression, ...]
    def evaluate(self, interpretation: Interpretation) -> set[Individual]:
        result: set[Individual] = set()
        for operand in self.operands: result |= operand.evaluate(interpretation)
        return result

@dataclass(frozen=True)
class Complement:
    operand: ClassExpression
    def evaluate(self, interpretation: Interpretation) -> set[Individual]:
        return set(interpretation.domain) - self.operand.evaluate(interpretation)

@dataclass(frozen=True)
class Exists:
    property_name: str
    filler: ClassExpression
    def evaluate(self, interpretation: Interpretation) -> set[Individual]:
        targets = self.filler.evaluate(interpretation)
        edges = interpretation.properties.get(self.property_name, set())
        return {source for source, target in edges if target in targets and source in interpretation.domain}

@dataclass(frozen=True)
class ForAll:
    property_name: str
    filler: ClassExpression
    def evaluate(self, interpretation: Interpretation) -> set[Individual]:
        targets = self.filler.evaluate(interpretation)
        edges = interpretation.properties.get(self.property_name, set())
        return {source for source in interpretation.domain if all(target in targets for s, target in edges if s == source)}

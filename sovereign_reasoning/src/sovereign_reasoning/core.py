"""Small deterministic Datalog-style core with traceable derivations.

This is a bounded rule engine, not a complete OWL 2 DL implementation.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable, Mapping

Term = str | int | float | bool

class TruthValue(str, Enum):
    TRUE = "true"
    FALSE = "false"
    UNKNOWN = "unknown"
    INCONSISTENT = "inconsistent"

@dataclass(frozen=True)
class Fact:
    predicate: str
    arguments: tuple[Term, ...]
    source: str = field(default="asserted", compare=False, hash=False)
    def __post_init__(self) -> None:
        if not self.predicate or not isinstance(self.predicate, str):
            raise ValueError("predicate must be a non-empty string")
        if not isinstance(self.arguments, tuple):
            object.__setattr__(self, "arguments", tuple(self.arguments))

@dataclass(frozen=True)
class Atom:
    predicate: str
    arguments: tuple[Term | str, ...]

@dataclass(frozen=True)
class Rule:
    name: str
    body: tuple[Atom, ...]
    head: Atom
    description: str = ""
    def __post_init__(self) -> None:
        if not self.name or not self.body:
            raise ValueError("rules require a name and a non-empty body")
        body_variables = {value[1:] for atom in self.body for value in atom.arguments
                          if isinstance(value, str) and value.startswith("?")}
        head_variables = {value[1:] for value in self.head.arguments
                          if isinstance(value, str) and value.startswith("?")}
        if not head_variables.issubset(body_variables):
            raise ValueError("every rule-head variable must occur in the rule body")

@dataclass(frozen=True)
class Derivation:
    conclusion: Fact
    rule_name: str
    premises: tuple[Fact, ...]
    iteration: int

@dataclass
class ClosureResult:
    facts: frozenset[Fact]
    derivations: tuple[Derivation, ...]
    iterations: int
    converged: bool

class RuleEngine:
    """Finite, monotonic forward-chaining engine using a least fixpoint."""
    def __init__(self, rules: Iterable[Rule] = (), max_iterations: int = 1000):
        if max_iterations < 1:
            raise ValueError("max_iterations must be positive")
        self.rules = list(rules)
        self.max_iterations = max_iterations

    @staticmethod
    def _match(atom: Atom, fact: Fact, binding: Mapping[str, Term]) -> dict[str, Term] | None:
        if atom.predicate != fact.predicate or len(atom.arguments) != len(fact.arguments):
            return None
        result = dict(binding)
        for pattern, value in zip(atom.arguments, fact.arguments):
            if isinstance(pattern, str) and pattern.startswith("?"):
                key = pattern[1:]
                if key in result and result[key] != value:
                    return None
                result[key] = value
            elif pattern != value:
                return None
        return result

    def _join(self, body: tuple[Atom, ...], facts: set[Fact]):
        states: list[tuple[dict[str, Term], tuple[Fact, ...]]] = [({}, ())]
        for atom in body:
            next_states = []
            for binding, premises in states:
                for fact in sorted(facts, key=lambda item: (item.predicate, repr(item.arguments))):
                    matched = self._match(atom, fact, binding)
                    if matched is not None:
                        next_states.append((matched, premises + (fact,)))
            states = next_states
            if not states:
                break
        return states

    def closure(self, initial_facts: Iterable[Fact]) -> ClosureResult:
        facts = set(initial_facts)
        derivations: list[Derivation] = []
        for iteration in range(1, self.max_iterations + 1):
            additions: list[tuple[Fact, Derivation]] = []
            for rule in self.rules:
                for binding, premises in self._join(rule.body, facts):
                    args = tuple(binding[x[1:]] if isinstance(x, str) and x.startswith("?") else x for x in rule.head.arguments)
                    conclusion = Fact(rule.head.predicate, args, source=f"inferred:{rule.name}")
                    if conclusion not in facts:
                        additions.append((conclusion, Derivation(conclusion, rule.name, premises, iteration)))
            if not additions:
                return ClosureResult(frozenset(facts), tuple(derivations), iteration - 1, True)
            # Stable order makes runs reproducible.
            for fact, derivation in sorted(additions, key=lambda item: (item[0].predicate, repr(item[0].arguments), item[1].rule_name)):
                if fact not in facts:
                    facts.add(fact)
                    derivations.append(derivation)
        return ClosureResult(frozenset(facts), tuple(derivations), self.max_iterations, False)

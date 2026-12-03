"""Minimal deterministic ontology/rule-engine example."""
from sovereign_reasoning import Ontology, Rule, ReasoningEngine
from sovereign_reasoning.core import Atom

ot = Ontology("urn:example:family")
ot.add_fact("parent", "alice", "bob")
ot.add_fact("parent", "bob", "cara")
ot.add_rule(Rule("parent_is_ancestor", (Atom("parent", ("?x", "?y")),), Atom("ancestor", ("?x", "?y"))))
ot.add_rule(Rule("ancestor_transitive", (Atom("ancestor", ("?x", "?y")), Atom("parent", ("?y", "?z"))), Atom("ancestor", ("?x", "?z"))))

result = ReasoningEngine().run(ot)
for fact in sorted(result.facts, key=lambda item: (item.predicate, repr(item.arguments))):
    print(fact)
print("Converged:", result.converged)
print("Derivations:", len(result.derivations))

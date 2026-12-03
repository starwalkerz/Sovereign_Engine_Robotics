# Sovereign Reasoning

A portable, MIT-licensed, dependency-free-by-default ontology, deterministic reasoning and meta-reasoning subsystem for Sovereign Engine.

## Design

`sovereign_reasoning/` is a self-contained sibling package. Its core has no runtime dependencies and does not modify or import the Sovereign execution kernel. OWLAPY and RDFLib are optional interoperability dependencies, not the reasoning engine itself.

The subsystem contains two synchronous computational cycles:

1. **Reasoning cycle:** evaluates a finite, monotonic rule set to a least fixpoint and records each derived fact's rule and premises.
2. **Meta-reasoning cycle:** assesses convergence, iteration limits and derivation characteristics, then emits a review recommendation.

A host KAIROS clock may schedule these cycles. The included scheduler is a deterministic due-time adapter; it does not create threads, timers or hard-real-time guarantees.

## Current formal scope

The native engine implements a bounded Datalog-style positive-rule subset with deterministic forward chaining. The expression evaluator supports named classes, intersection, union, complement, existential restrictions and universal restrictions over an explicitly supplied finite interpretation.

This is **not** a complete OWL 2 DL reasoner, does not implement full Description Logic tableaux, and does not claim complete OWL 2 RL conformance. The explicit finite interpretation uses closed finite-domain set semantics for expression evaluation. The rule engine uses monotonic positive facts. Unknown information must not be treated as false in any open-world adapter.

The optional OWLAPY/RDFLib adapters are interoperability boundaries. Installing them does not silently upgrade the native engine to complete OWL 2 DL reasoning. Owlready2 is not a dependency and is not imported.

## Install

From the parent repository:

```bash
python -m pip install -e ./sovereign_reasoning
```

Optional ontology interoperability:

```bash
python -m pip install -e "./sovereign_reasoning[ontology]"
```

Development:

```bash
python -m pip install -e "./sovereign_reasoning[dev]"
python -m pytest sovereign_reasoning/tests -q
```

## Minimal example

```python
from sovereign_reasoning import Ontology, Rule, ReasoningEngine
from sovereign_reasoning.core import Atom

o = Ontology("urn:example:family")
o.add_fact("parent", "alice", "bob")
o.add_rule(Rule(
    "parent_is_ancestor",
    (Atom("parent", ("?x", "?y")),),
    Atom("ancestor", ("?x", "?y")),
))
result = ReasoningEngine().run(o)
for fact in sorted(result.facts):
    print(fact)
```

## Integration boundaries

- **Sovereign kernel:** no dependency and no changes required.
- **Kairos:** optional host-driven scheduling through `sovereign_reasoning.kairos.CycleScheduler`.
- **LLM:** `sovereign_reasoning.llm.OntologyProposal` accepts provider-neutral candidate facts and rules. Proposals are validated and require explicit `approved=True` before mutation. No model provider is imported or invoked.
- **OWLAPY/RDFLib:** optional import/export and semantic-web interoperability.

## Safety and correctness

- Model-generated statements are proposals, not authoritative facts.
- Rules are explicit, named and inspectable.
- Derivations retain premises and rule identifiers.
- Iteration limits produce `converged=False`, never a false success.
- The current core is monotonic; rule deletion, negation-as-failure and non-monotonic revision are deliberately excluded.
- Ontology edits and rule changes should be versioned and reviewed by the host application.

## Licence

MIT. The optional dependency licences remain those of their respective projects; review the resolved dependency tree before redistribution.

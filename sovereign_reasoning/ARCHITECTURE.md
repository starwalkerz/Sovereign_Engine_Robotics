# Architecture and implementation boundaries

## Package layout

- `core.py`: immutable facts, positive rule representation, deterministic joins, fixpoint closure and derivation provenance.
- `expressions.py`: finite-interpretation set semantics for a selected class-expression subset.
- `ontology.py`: dependency-free ontology container and optional RDFLib/OWLAPY probes.
- `reasoning.py`: reasoning-cycle facade.
- `meta_reasoning.py`: supervisory assessment and recommendations.
- `runtime.py`: synchronous twin-cycle composition.
- `kairos/`: host-driven scheduling adapter with no robotics dependency.
- `llm/`: provider-neutral proposal contracts with explicit approval before ontology mutation.
- `validation.py`: explicit positive/negative fact-pair checks; not full DL consistency.
- `tests/`: focused package tests.

## Twin-cycle semantics

The reasoning cycle computes a monotonic closure from asserted and supplied facts. The meta cycle inspects the result and reports whether the fixpoint was reached within the configured budget. Meta-reasoning does not rewrite rules, facts or authority automatically. A host may review its recommendations and submit a new versioned ontology in a later cycle.

## KAIROS scheduling

`CycleScheduler.due(now)` returns whether the reasoning and meta cycles are due at a monotonic timestamp supplied by the host. The host owns the clock, scheduling, persistence, lifecycle and exception policy. No real-time guarantees are implied.

## Extension roadmap

1. Expand the tested OWL 2 RL rule catalogue and document each rule against the W3C profile.
2. Add explicit negative assertions and four-valued inconsistency handling without conflating unknown and false.
3. Add ontology import/export round-trip tests through OWLAPY/RDFLib.
4. Add rule dependency analysis, cycle detection and bounded incremental recomputation.
5. Add proof validation and independently checkable derivation certificates.
6. Add LLM proposal schemas with approval gates and immutable version history.
7. Consider a separate tableau/Description Logic module if full OWL 2 DL entailment is required.

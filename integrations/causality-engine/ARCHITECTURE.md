
# Causality Engine Architecture

## 1. Purpose

Causality Engine is an independent, domain-independent causal-set
analysis package.

Its computational foundation is a partially ordered set of
discrete events.

## 2. Architectural layers

### Event layer

Defines events, state representations, timestamps, measures
and metadata.

### Partial-order layer

Defines directed causal ordering, reachability, predecessors,
successors, transitive closure and intervals.

### Measure layer

Provides event counting and weighted measures.

### Structural analysis layer

Provides geometry profiles, horizon observations,
attractor candidates and bottleneck diagnostics.

### Higher-order analysis

Provides clustering and structural regime diagnostics.

### Discovery and validation

Separates candidate causal relationships from established
ordering and evidence-backed relationships.

### Adapter layer

Allows external domains to provide event representations,
ordering rules and causal evidence.

## 3. Mathematical model

The basic structure is:

P = (E, ≺)

Where:

- E is a set of events.
- ≺ is an irreflexive, transitive partial order.

The implementation represents this relation through a
directed acyclic graph.

An interval between events x and y is:

I(x,y) = {z ∈ E : x ≺ z ≺ y}

The interval cardinality is:

|I(x,y)|

This provides a basic measure of the discrete causal structure.

## 4. Domain independence

The core does not define what constitutes a meaningful event
or what makes two events causally related.

Those decisions belong to domain adapters and evidence providers.

The mathematical engine evaluates the resulting structure.

## 5. Epistemic constraints

The following distinctions are mandatory:

- Observation is not deduction.
- Temporal ordering is not causation.
- Dependency is not automatically causal influence.
- Structural connectivity is not proof of causal influence.
- A candidate relationship is not a validated relationship.

## 6. Sovereign integration

Sovereign Reasoning may consume Causality Engine as an optional
external package.

The integration should:

1. Receive a formal synthesis.
2. Convert relevant information into events.
3. Establish admissible partial ordering.
4. Execute causal-set analysis.
5. Return results with provenance and epistemic status.

Causality Engine must remain independently usable.

## 7. Dependencies

The core uses only the Python standard library.

Pytest is an optional development dependency.

## 8. Limitations

The initial implementation provides structural graph diagnostics.

It does not claim to implement a complete physical causal-set
theory, relativistic spacetime reconstruction, statistical
causal inference or experimentally validated causal discovery.

Those capabilities require separately specified mathematical
models and validation procedures.

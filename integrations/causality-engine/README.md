
# Causality Engine

A domain-independent causal-set analysis engine.

Causality Engine generalises the computational architecture of
Causalitybot into an independent Python package.

It provides a mathematical and analytical foundation for working
with discrete events, causal partial orders, intervals, structural
geometry, horizons, attractors, bottlenecks, clusters and regimes.

## Features

- Causal event representation
- Directed acyclic partial-order graphs
- Reachability and transitive closure
- Causal intervals
- Counting and weighted measures
- Structural causal geometry
- Horizon diagnostics
- Attractor candidates
- Structural bottleneck analysis
- Causal clustering
- Structural regime diagnostics
- Conservative causal hypothesis generation
- Evidence provenance
- Domain adapter interface

## Installation

Python 3.10 or later.

From the project directory:

```bash
python -m pip install .
```

For development:

```bash
python -m pip install -e ".[dev]"
```

## Basic usage

```python
from causality_engine import CausalEvent, CausalPoset

graph = CausalPoset()

graph.add_event(CausalEvent("A"))
graph.add_event(CausalEvent("B"))
graph.add_event(CausalEvent("C"))

graph.add_relation("A", "B")
graph.add_relation("B", "C")

print(graph.reachable("A", "C"))
print(graph.topological_order())
```

## Analysis

```python
from causality_engine import (
    CausalAttractor,
    BottleneckScanner,
    HorizonDetector,
)

print(CausalAttractor().analyse(graph))
print(BottleneckScanner().analyse(graph))
print(HorizonDetector().analyse(graph))
```

## Domain independence

The mathematical core has no assumptions about:

- Financial markets
- Price or volume
- Robotics
- Physical sensors
- Geospatial observations
- Specific ontologies
- Language models

Domain-specific event construction and ordering are supplied through
adapters.

## Important epistemic distinction

Temporal ordering is not causation.

A directed path in the partial order establishes ordering,
not necessarily causal influence.

Causal hypotheses require explicit domain evidence and must be
validated separately.

Structural geometry and attractor scores are analytical
diagnostics, not automatically physical or causal laws.

## Testing

```bash
python -m pytest
```

## Example

```bash
python examples/basic_analysis.py
```

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md).

## License

MIT.

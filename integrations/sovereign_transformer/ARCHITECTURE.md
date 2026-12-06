# Architecture

## Package boundaries

```text
sovereign_transformer/
├── core/          # pure-Python tensor/autograd, attention, compact transformer, HTTP hook
├── ontology_math/ # graph topology, GraphRAG retrieval, deterministic FSM masks
├── bridge/        # immutable proposals, provenance, temporal causal observations
├── tests/
└── examples/
```

### Core

`Tensor` is a small reverse-mode autodiff graph over flat Python lists. It supports scalar/1D/2D storage, equal-shape/scalar elementwise operations, 2D matrix multiplication, vector softmax, ReLU, GELU, and vector layer normalization. `CompactGraphTransformer` is a small inference-oriented reference model with sinusoidal positions, graph-biased multi-head attention, residual normalization, an MLP, and inspectable attention maps. The attention implementation uses identity Q/K/V projections; learned projections are intentionally not implied by this first implementation.

`HTTPInferenceProvider` is an optional transport hook, not a model runtime. Request and response schema mapping remains configurable and outside the package's authority.

### Ontology mathematics

- `spectral.py`: triples to adjacency, BFS distances, additive distance bias, combinatorial Laplacian, Jacobi eigensolver, and low-frequency positional encodings.
- `graph_rag.py`: exact cosine similarity, prototype ranking, bounded k-hop extraction, and personalized PageRank.
- `automata.py`: deterministic transition table and per-state vocabulary mask. Only explicitly supplied symbols/transitions are accepted.

### Bridge

`TransformerProposal` is frozen and contains predicate, arguments, confidence, source model, attention trace, monotonic timestamp, and provenance key/value pairs. Validation returns decisions without mutation. The causal bridge requires host-supplied pre-state proposals, an already-authorized action event, and post-state proposals. Strict timestamp order is necessary but not sufficient for causal inference; the returned statuses are bounded observation assessments.

## Dependency and authority rules

- Runtime imports are Python standard library only.
- No dependency on Robotics, `sovereign_reasoning`, a kernel, a provider SDK, or a hardware interface.
- No ontology mutation, kernel authorization, persistence writes, or actuator calls.
- No background thread or wall-clock timestamp acquisition.
- Integration into Robotics occurs later through a separately reviewed adapter.

## Deliberate v0.1 limitations

The transformer is a compact reference implementation, not a performant general-purpose deep-learning framework. Q/K/V projections are identity mappings; fine-tuning updates only the output bias; the Tensor autograd primitives are not yet the model's parameter-training backend. Spectral routines are dense and intended for small graphs. The causal bridge records temporal consistency and declared effects; it cannot establish scientific causation by itself.

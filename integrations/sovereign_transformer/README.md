# sovereign_transformer

**Standalone, MIT-licensed, ontology-aware transformer primitives.** Python 3.11+, zero third-party runtime dependencies.

`sovereign_transformer` is designed as an optional sibling package staged at `Sovereign_Engine_Robotics/integrations/sovereign_transformer/`. It is not part of the Robotics runtime, does not modify `sovereign_reasoning`, and is not imported or activated by the kernel.

## Scope

The package provides four related capabilities:

- **Compact pure-Python transformer inference:** token embeddings, sinusoidal positional encodings, graph-biased multi-head self-attention, an MLP block, logits, attention inspection, vocabulary masks, and a deliberately small output-bias fine-tuning hook.
- **Ontology mathematics and GraphRAG primitives:** graph shortest paths, additive attention biases, graph Laplacians, Jacobi eigenvector approximations, cosine prototype retrieval, personalized PageRank, and bounded k-hop subgraphs.
- **Deterministic decoding constraints:** finite-state-machine transitions compiled from explicitly supplied ontology symbols; illegal vocabulary entries receive a `-inf` logit and therefore exactly zero softmax probability.
- **Grounding and temporal records:** immutable transformer proposals, explicit confidence/arity/entity checks, conversion to `(predicate, args)` tuples, and read-only pre-state/action/post-state temporal verification records.

The included `Tensor` class is a small reverse-mode autograd primitive supporting scalar and dense 1D/2D tensors, element-wise arithmetic, matrix multiplication, softmax, ReLU, GELU, and vector layer normalization. It is intentionally not a general NumPy replacement.

## Trust boundary

The governing invariant is: **intelligence may propose; deterministic software decides what may execute.**

- A transformer output is an untrusted candidate, not an accepted ontology fact.
- Proposal validation is a pure check that returns accepted/rejected records; it does not mutate an ontology.
- `as_atom()` creates an Atom-compatible data tuple only. It does not assert that a downstream reasoner has accepted the fact.
- A causal verification record is an observation-based temporal assessment, not proof of causation. Correlation, confounding, sensor error, missing observations, and incorrect expected-effect declarations remain possible.
- An `AuthorizedActionEvent` is a record supplied by the host after authorization. This package cannot authorize actions, access the kernel, mutate runtime state, or operate actuators.
- Host code supplies monotonic timestamps. The package creates no background threads and does not read wall-clock time.

## Numerical and performance boundaries

This is a transparency-first reference implementation. Python lists and scalar loops are appropriate for small demonstrations, compact domain models, tests, and low-volume telemetry. They are not competitive with optimized tensor libraries or accelerators for large models, long sequences, or high-throughput training.

The compact transformer uses identity Q/K/V projections to keep the graph-bias path inspectable. Its training helper updates only the output bias; it is not full end-to-end optimizer support. The autograd tensor engine is provided as a separate primitive and is not silently wired into every transformer parameter. Laplacian eigenvectors use a Jacobi approximation; convergence depends on matrix size, iteration limit, and tolerance.

For larger models, use an external inference service and keep this package as the ontology, retrieval, masking, and grounding layer.

## External inference

`HTTPInferenceProvider` uses only `urllib.request` and JSON. It is intentionally provider-neutral: callers supply `request_builder` and `response_reader` functions to map a server's request/response schema. It does not claim that every Ollama, llama.cpp, ONNX Runtime, or Triton endpoint shares one wire protocol. Authentication headers, endpoint paths, payload shape, and response parsing are host configuration.

## Install

From this directory:

```bash
python -m pip install .
```

For tests:

```bash
python -m pip install '.[test]'
python -m pytest -q
```

No third-party package is required at runtime. `pytest` is an optional development dependency only.

## Run the demo

From this directory:

```bash
PYTHONPATH=src python examples/ontology_graph_transformer_demo.py
```

The demo builds a tiny equipment-state ontology, derives graph attention bias and Laplacian encodings, runs a masked transformer forward pass, and submits timestamped observations to the causal bridge.

## Integration staging

Copy this complete directory to:

```text
Sovereign_Engine_Robotics/integrations/sovereign_transformer/
```

Do not add it to the Robotics root dependencies or import it from the runtime yet. First install/test it independently, review its public interface, and only then design a small Robotics-side adapter. The adapter should translate host-owned event/proposal data; the package itself must remain domain-agnostic.

## License

MIT. See `LICENSE`.

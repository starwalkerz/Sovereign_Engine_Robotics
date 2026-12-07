# Sovereign Stirpes

`sovereign-stirpes` is an **optional downstream observer** for completed Sovereign Engine artifacts. It canonicalizes reasoning, causal-poset, transformer, and execution-verdict outputs; computes fingerprints and lineage clades; stores records; and exposes public and privileged lineage analytics.

It is deliberately outside the decision path. It does not propose actions, alter reasoning, authorize execution, modify a causal poset, or feed analytics back to an upstream component.

## Placement and installation

This package lives at `integrations/stirpes/` and is not included in the root project's wheel. Install it separately:

```bash
python -m pip install -e integrations/stirpes
python -m pip install -e "integrations/stirpes[test]"
python -m pytest integrations/stirpes/tests -q
```

The package itself is Python 3.11+ and standard-library-only. The adapters use duck typing and serialized mappings; they do not import the upstream packages.

## Quick start

```python
from sovereign_stirpes import StirpesRecorder, reasoning_result_fingerprint

fingerprint = reasoning_result_fingerprint(reasoning_result, meta_assessment)
recorder = StirpesRecorder()
record = recorder.record(fingerprint, session_id="run-001")
print(record.class_hash, record.clade_hash)
```

For the causal and transformer packages:

```python
from sovereign_stirpes import causal_poset_fingerprint, transformer_output_fingerprint

causal_fp = causal_poset_fingerprint(poset)
transformer_fp = transformer_output_fingerprint(completed_forward_output)
```

The transformer adapter consumes the completed mapping returned by `CompactGraphTransformer.forward()` or `.probabilities()`; it does not run inference itself.

## Fingerprint identity

A `Fingerprint` contains ranking, sorted survivor IDs, topology classes, topology type, convergence depth, optional capacity, confidence bounds, composite scores, attention/decision entropy, module/phase traces, deterministic verdict codes, and non-sensitive metadata.

`canonical_form()` produces compact, sorted-key UTF-8 JSON with stable six-decimal numeric normalization. `class_hash()` is SHA-256 over those bytes. Identity does not depend on encryption, persistence format, or settlement network.

A clade hash is SHA-256 over the concatenation of sorted member class hashes. Callers may provide a known clade membership set to `StirpesRecorder.record`; without one, a record is assigned a singleton clade.

## Distance and trees

The pure-Python `moduli_distance` combines:
- interleave distance over ranking/survivor structure;
- a Weisfeiler-Lehman-style topology signature distance;
- one-dimensional Wasserstein distance over composite-score values.

The package also provides a four-point additivity diagnostic, neighbor joining, and UPGMA. These are deterministic exploratory tools, not claims of causal identification or specialist phylogenetic inference.

## Storage, encryption, settlement

`InMemorySettlementStore` and append-only `JSONLSettlementStore` are included. A caller may inject any object implementing `PayloadCipher`; a standard-library HMAC-CTR encrypt-then-MAC implementation is provided for controlled/testing use. It is a small self-contained construction, not a substitute for a reviewed production AEAD library. Never reuse a nonce with a given key.

Settlement is disabled by default. `SettlementConfig.network` defaults to `tezos-etherlink`, but the network and backend are user-definable. No chain SDK, wallet, RPC client, Web3 dependency, or chain-specific transaction code is included. An optional backend can implement `SettlementBackend` independently. Blockchain settlement can remain disabled entirely.

## Privacy and lens

The public lens exposes clade census/transitions, regime shift, Shannon entropy, normalized Jensen-Shannon divergence, and session-by-clade counts.

Privileged queries require an explicit `RevealGate` token and expose verdict distributions, proposal/kernel veto rates, topology-type distributions, and clearly labeled Pagel-lambda/Blomberg-K-style correlation proxies against caller-supplied traits. The phylogenetic values are **approximations**, not validated phylogenetic estimators.

## Dependency direction

Upstream packages must never import `sovereign_stirpes`. The package tests scan the repository's upstream Python sources with the AST and fail if they import Stirpes. No upstream source, root package metadata, runtime, safety gate, or dispatch code is modified by this integration.

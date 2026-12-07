# Architecture

Stirpes is a leaf-node observer:

`completed artifact -> adapter -> Fingerprint -> canonical bytes -> class hash -> clade/record -> store -> lens`

There is no reverse edge. Adapters consume completed artifacts by duck typing or serialized mappings. They do not import or invoke upstream engines.

## Artifact adapters

- Reasoning: reads `ReasoningResult` (`facts`, `derivations`, `iterations`, `converged`, `added_facts`) and optional `MetaAssessment` (`warnings`, `recommendation`, `derived_count`, `duplicate_derivations`).
- Causality: reads `CausalPoset.events`, `edges`, and its read-only query methods (`topological_order`, `ancestors`, `descendants`, `predecessors`, `successors`). Event measures and metadata are included only when present.
- Transformer: consumes a completed `forward()` / `probabilities()` result mapping containing `logits`, `attention`, `hidden`, `embedding`, and optionally `probabilities`, plus optional token IDs and config metadata.
- Execution verdicts: accepts a mapping or an immutable object with the documented fields.

## Identity and clades

Canonical serialization is compact UTF-8 JSON with sorted keys, deterministic collection ordering, finite numbers only, and six decimal places for floats. SHA-256 produces a class hash. A clade hash is SHA-256 of concatenated sorted class-hash strings. Encryption and settlement are orthogonal.

The recorder keeps a bounded FIFO record set (default 2,000 leaves). Clade membership is explicit input to avoid silently changing historical clade identity when new observations arrive.

## Distance and trees

`moduli_distance = w1*D_interleave + w2*D_WL + w3*D_Wasserstein`. The WL-style component is a deterministic topology signature comparison. The four-point condition reports the maximum quartet gap. UPGMA and neighbor joining return deterministic guide-tree edge lists.

## Settlement

`SettlementConfig` is generic and disabled by default. `tezos-etherlink` is the default network label only. Backend selection is caller-defined. No blockchain-specific dependency is installed or imported.

## Privacy

The JSONL store can write plaintext records or encrypted envelopes. `PayloadCipher` is a pluggable interface. `HMACCTRCipher` is a stdlib-only authenticated stream construction included for test/controlled use; production should inject a reviewed AEAD implementation. Privileged lens methods require `RevealGate`.

## Non-goals

Stirpes does not infer causation from co-occurrence, authorize or veto execution, make legal/safety determinations, or provide statistically validated Pagel lambda / Blomberg K estimates.

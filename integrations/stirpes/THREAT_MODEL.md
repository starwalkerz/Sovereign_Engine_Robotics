# Threat model and trust boundaries

## Protected assets
- Privileged verdict and proposal/kernel outcome records.
- Session identifiers and artifact metadata.
- Integrity of serialized settlement records.

## Trust boundaries
- Upstream artifacts are treated as data, not instructions.
- The Stirpes package is a downstream sink and has no callback into upstream packages.
- Public lens methods expose aggregate lineage structure; privileged methods require a `RevealGate`.
- Encryption keys and settlement backend credentials remain caller-owned and are never persisted by Stirpes.

## Risks and mitigations
- **Tampered encrypted records:** authenticated encryption interface; included HMAC-CTR construction authenticates associated data and ciphertext.
- **Nonce reuse:** fresh random 128-bit nonce per encryption; callers must retain the key and avoid cloning nonce state.
- **Sensitive analytics exposure:** privileged methods require an explicit token.
- **Unbounded growth:** recorder uses bounded FIFO retention; JSONL persistence is intentionally append-only and needs an external retention policy.
- **Upstream coupling:** AST test rejects imports of upstream package names into Stirpes and Stirpes imports into upstream sources.
- **Misleading causal interpretation:** documentation labels lineage and phylogenetic metrics as descriptive approximations, not causal proof.

## Operational guidance
Use a reviewed AEAD provider for production sensitive payloads, protect RevealGate tokens, restrict file permissions on JSONL stores, and use an independently reviewed settlement adapter. Blockchain settlement is disabled unless explicitly enabled by the caller.

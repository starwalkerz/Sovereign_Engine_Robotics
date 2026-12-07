# Optional integrations

Optional adapters and downstream observers live here. They are independently installable and are not imported by the Sovereign Engine core. Each integration owns its dependencies, tests, and activation boundary.

- `causality-engine/` — domain-independent causal-set and partial-order analysis.
- `sovereign_transformer/` — optional compact transformer and ontology graph primitives.
- `stirpes/` — optional downstream fingerprint, lineage, clade, settlement-record, and analytics observer.

No integration is activated merely by being present in this directory.

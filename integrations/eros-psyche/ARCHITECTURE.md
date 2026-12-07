# Architecture and authority boundaries

```text
Main Engine active task + consulting daemons
                  |
        EngineBoundary adapter
                  | EnginePermit (exact domain/context/hash)
                  v
Stirpes records --> Eros --> authorized evidence bundle
                              |             |
                         LLM sister   Transformer sister
                              \             /
                               Psyche synthesis
                                      |
                              Hypothesis proposals
                                      |
                         Human review (default)
                         or engine-authorized auto-test
                                      |
                              Test result/outcome
                                      |
                              Stirpes Recorder
```

## Invariants

1. This package is optional and is never imported by the root engine.
2. No LLM/transformer/provider package is imported. Hypothesis generation and testing are injected interfaces.
3. Only the main engine adapter can supply the active context permit. The integration requires an exact task match and consulting-daemon attestations.
4. Eros is read-only and excludes records without exact domain, context and context-hash provenance.
5. User scopes narrow each sister's view independently; they cannot widen the engine permit.
6. Psyche cannot cite records outside the union of the two sister views.
7. Human review is the default. Autonomous testing requires an explicit permit from the main engine.
8. Testing produces outcomes, not silent modifications to trusted skills, policy, safety limits or production configuration.
9. Every generated hypothesis outcome is reported through the injected Stirpes recorder. Reporter failures are not swallowed.
10. No privileged Stirpes Lens methods or RevealGate token are used.

## Domain/context semantics

`domain_id`, `context_id` and `context_hash` are copied from the engine-issued permit. They are not user-selected filters. The task context is the currently active one, not a historical or inferred context. The engine adapter is responsible for obtaining any daemon consultations and deterministic authorization before returning a permit.

## Scope semantics

Synthesis is the default and uses built-in neutral sister instructions. Independent mode requires two skill-shaped Markdown files. Each sister receives its own filtered `EvidenceBundle` and a bounded UPGMA fingerprint-similarity guide tree; the generator can compare the perspectives but cannot access records outside either view. The guide tree expresses fingerprint similarity, not causal or ancestor/descendant relations. Scope metadata supports explicit clade/session allowlists and denylists plus a record cap.

## Learning semantics

Continuous improvement investigates recurring behavior of an existing task/skill. New proposition investigates a previously unhandled situation or candidate capability. Neither label grants execution authority. The injected tester must itself use approved simulation, replay or engine-governed test facilities.

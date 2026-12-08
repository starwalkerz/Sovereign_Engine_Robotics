# Eros / Psyche — optional upstream learning integration

Eros/Psyche is the upstream learning counterpart to the downstream `integrations/stirpes/` observer. Stirpes records completed activity; Eros reads its public lens; Psyche forms and tests hypotheses; the main Sovereign Engine remains the authority for active task, domain, context, daemon consultation and authorization.

## Design

- **Eros** is read-only. It consumes an existing `StirpesLens` and only selects records whose payload contains an exact match for the engine-authorized `domain_id`, `context_id`, and `context_hash`. Legacy/unscoped records are excluded.
- **Psyche** presents two separately bounded views: an LLM sister and a transformer sister. Their views may differ in independent mode. Each view receives a bounded UPGMA fingerprint-similarity guide tree built with Stirpes distance/tree primitives (not a causal or ancestor tree). A hypothesis may cite only evidence visible to at least one sister.
- **Main engine boundary** supplies an `EnginePermit` after resolving the live task and consulting its daemons. The integration rejects mismatched task IDs, missing daemon attestations and unauthorized autonomous execution. `EnginePermit` is a typed host-supplied context projection, not a cryptographically signed token; it is not proof that may be presented back to Sovereign to obtain authority.
- **Learning domains** are `continuous_improvement` and `new_proposition`.
- **Scope mode** defaults to `synthesis`, requiring no scope files. `independent` requires `scopes/llm/SKILL.md` and `scopes/transformer/SKILL.md` (or an alternate supplied scope root). Files use skill-style YAML frontmatter and Markdown instructions.
- **Execution mode** defaults to `human`. Without a reviewer, proposals remain `pending_review`. `autonomous` is opt-in and requires an explicit engine permit. Autonomous mode tests hypotheses; it does not silently rewrite skills, policies or production configuration.
- **Stirpes reporting** is required by the coordinator. Every hypothesis outcome is written through an injected Stirpes recorder, preserving task/domain/context provenance.

The integration is content-neutral: it defines contracts and orchestration, not a particular LLM, transformer, simulator, robot, business domain or model provider. Model-assisted hypothesis generation and test execution are injected protocols. The main engine adapter is also injected; no engine internals are imported by this package.

## Install

From this directory:

```bash
python -m pip install .
```

Install the existing Stirpes integration separately when using `StirpesLearningReporter`:

```bash
python -m pip install ../stirpes
```

No dependency is added to the root Sovereign Engine project.

## Integration contract

The host application constructs:

1. A `StirpesLens` over the intended read-only Stirpes records.
2. An `EngineBoundary` adapter whose `authorize_learning(request)` resolves the *currently active* task and returns `EnginePermit` only after deterministic engine and consulting-daemon checks.
3. A `Psyche` with an injected `HypothesisGenerator`.
4. A hypothesis tester and, for human mode, a reviewer.
5. A `StirpesLearningReporter` wrapping the existing `StirpesRecorder`.

Minimal composition:

```python
from sovereign_eros_psyche import (
    LearningCoordinator, LearningRequest, LearningDomain,
    ExecutionMode, ScopeMode, Psyche, StirpesLearningReporter,
)
from sovereign_eros_psyche.reporting import StirpesLearningReporter

coordinator = LearningCoordinator(
    engine_boundary=engine_boundary,
    stirpes_lens=stirpes_lens,
    psyche=Psyche(hypothesis_generator),
    tester=hypothesis_tester,
    reviewer=human_reviewer,  # omit to leave proposals pending review
    reporter=StirpesLearningReporter(stirpes_recorder),
    scope_root="integrations/eros-psyche/scopes",
)

outcomes = coordinator.run(LearningRequest(
    task_id=active_task_id,
    domain=LearningDomain.CONTINUOUS_IMPROVEMENT,
    scope_mode=ScopeMode.SYNTHESIS,
    execution_mode=ExecutionMode.HUMAN,
))
```

For new propositions, set `domain=LearningDomain.NEW_PROPOSITION`. For independent scopes, set `scope_mode=ScopeMode.INDEPENDENT`; both sister files are required. For autonomous testing, set `execution_mode=ExecutionMode.AUTONOMOUS`; the main engine must explicitly grant `autonomous_learning=True`.

## Provenance requirement

To be eligible for Eros retrieval, each Stirpes record's payload must contain:

```python
{
    "domain_id": "the-active-engine-domain",
    "context_id": "the-active-engine-context",
    "context_hash": "the-engine-issued-context-hash",
}
```

These values must be supplied by the main engine's existing recording path, not guessed by Eros or Psyche. Exact matching prevents cross-domain/context contamination. Records without these fields remain in Stirpes but are not used as learning evidence.

## Testing

```bash
python -m pytest -q
```

The tests use deterministic fakes for engine authorization, hypothesis generation, review and testing. They do not claim live model, daemon, robotics or production execution.

## Current repository boundary

The source snapshot used for this integration does not expose a concrete consulting-daemon registry or a single public `authorize_learning` method. Accordingly, this package defines the strict `EngineBoundary` protocol rather than inventing a daemon implementation or reaching into private engine state. The host must implement that adapter using the engine's actual active-task and daemon mechanisms before activation. The adapter and Stirpes lens are trusted host configuration in this in-process integration. If Eros/Psyche is moved to an untrusted worker process, do not pass it a broad live `StirpesLens`; have the trusted host supply only the already-authorized, provenance-filtered evidence projection. Likewise, the existing Stirpes recorder accepts arbitrary payload metadata; the host's downstream recording call must stamp the three exact provenance fields above for Eros to retrieve those records.

**Authority invariant:** Stirpes supplies historical evidence, not permissions. Eros retrieves and filters evidence; Psyche generates hypotheses and learning proposals. Neither may modify Sovereign policy, grant permissions or apply changes to authoritative state. Every proposed operational or policy change must return to Sovereign and pass its normal authorization and approval path.

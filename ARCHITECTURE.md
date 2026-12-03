# Sovereign Engine — System Architecture

## 1. Purpose and system boundary

Sovereign Engine is a deterministic execution kernel with optional, replaceable
intelligence and domain-specific extensions. It is designed to accept
probabilistic interpretations and proposals without delegating execution
authority to a language model.

The repository is organized around three sibling Python packages:

- `sovereign/` — the general-purpose execution kernel.
- `sovereign_robotics/` — robotics-specific temporal, sensor, actuator,
  safety-validation and simulation components.
- `sovereign_reasoning/` — a portable ontology and deterministic
  reasoning/meta-reasoning subsystem.

The sibling arrangement is deliberate. Robotics and reasoning can be
developed, installed and tested as separate subsystems. Neither is the
authority source for the core execution kernel, and neither should silently
change kernel policy.

The repository also contains two skill collections:

- `skills/` — general business and service-domain skills.
- `robotics/skills/` — robotics-domain skill definitions.

These are instruction bundles loaded through the kernel's skill interfaces;
they are not hardware drivers or permission grants.

## 2. Architectural invariants

The system is built around the following invariants:

1. **Deterministic authority.** Authorization, capability checks, state
   transitions and execution outcomes belong to deterministic runtime code.
2. **Proposals are not permissions.** LLM output, ontology proposals and skill
   instructions are untrusted inputs until validated and explicitly approved
   where approval is required.
3. **Explicit capabilities.** External actions are available only through
   registered capabilities and controlled handlers.
4. **Validated plans.** Execution plans bind proposed actions to identities,
   contracts, state revisions, evidence references and capability requirements.
5. **Durable intent and outcomes.** The runtime records execution intent and
   action outcomes so interrupted work can be inspected and reconciled.
6. **Uncertainty is preserved.** An unknown external outcome is not silently
   treated as success or automatically replayed.
7. **Replaceable intelligence.** Model providers can be changed without
   changing the deterministic execution boundary.
8. **Optional subsystems remain optional.** The kernel must not require a
   robotics device, simulator, ontology library, GPU or model provider merely
   to initialize.

## 3. System topology

```text
                         USER / EXTERNAL INPUT
                                  |
                                  v
                         INPUT + CONTEXT LAYER
                                  |
                    +-------------+-------------+
                    |                           |
                    v                           v
              SKILL RESOLUTION            LANGUAGE HANDLING
                    |                           |
                    +-------------+-------------+
                                  |
                                  v
                       OPTIONAL INTELLIGENCE
                     (interpretation / proposals)
                                  |
                                  v
                         PROPOSAL VALIDATION
                                  |
                                  v
                       DETERMINISTIC KERNEL
                  +---------------+----------------+
                  |               |                |
                  v               v                v
              PLANNING       AUTHORIZATION      EVIDENCE /
                  |           + RESERVATION      PROVENANCE
                  |               |                |
                  +---------------+----------------+
                                  |
                                  v
                           EXECUTION DISPATCH
                                  |
                     +------------+------------+
                     |                         |
                     v                         v
              REGISTERED HANDLERS        DURABLE JOURNAL
                     |                         |
                     v                         v
              RESULT VALIDATION          RECOVERY /
                     |                   RECONCILIATION
                     +------------+------------+
                                  |
                                  v
                       RECORDED EXECUTION RESULT

       Optional sibling subsystems (not execution authorities):
       - sovereign_robotics/
       - sovereign_reasoning/
```

The diagram shows logical responsibilities, not a claim that every workflow
must invoke every subsystem. A deterministic workflow can run without an LLM.
A non-robotics workflow does not load robotics components. Ontology reasoning
is used only when an application explicitly invokes it.

## 4. Core execution kernel: `sovereign/`

The core package owns application execution authority.

### 4.1 Core primitives

`sovereign/core/` contains foundational types and contracts, canonical
serialization and hashing, state and transition primitives, capabilities,
policy, budgets, events, results, errors, audit and provenance structures.

These types establish the data contracts used by higher-level runtime
components. They are not intended to embed model-specific or hardware-specific
behavior.

### 4.2 Harness and planning

`sovereign/harness/` contains the interfaces and components for request
context, language handling, interpretation, planning, validation,
authorization, execution and output handling.

The planner produces a structured execution plan. The harness validates
its shape, status, contract requirements and action/capability constraints.
A natural-language request or a model-generated action is not itself an
executable plan.

### 4.3 Capabilities and dispatch

`sovereign/capabilities/` defines the capability catalogue and integration
interfaces. `sovereign/runtime/` coordinates execution and dispatches
authorized actions to registered handlers.

Handlers receive an explicit action context and idempotency information.
They do not receive unrestricted authority merely because an LLM or skill
requested an operation.

### 4.4 Persistence and recovery

The runtime persistence components use SQLite-backed records for execution
runs, action outcomes, reservations and transition events. Recovery inspects
unfinished work and reconciles state against the relevant authoritative
backend where a handler supports that operation.

The runtime distinguishes pending, running, successful, failed and unknown
outcomes. An uncertain external result must remain unresolved until
handler-level reconciliation supplies authoritative evidence.

SQLite transactions and idempotency keys do not provide universal
distributed exactly-once execution. External handlers must implement
appropriate idempotency and reconciliation contracts.

### 4.5 Evidence and provenance

`sovereign/evidence/` contains claim, ledger, verification, contradiction
and audit components. Evidence records support traceability and review; they
do not make an unverified external statement true. The runtime must retain
the distinction between a proposal, evidence supporting a claim and an
authoritative execution result.

### 4.6 Language and model adapters

`sovereign/languages/` separates normalization, detection, terminology,
metadata, profiles and evaluation from domain execution logic.

`sovereign/models/` provides replaceable model interfaces and the Ollama
adapter/router implementation. Model availability is optional. Missing or
unreachable providers must be reported explicitly for model-dependent
operations and must not prevent deterministic workflows from running.

## 5. Skill architecture

Skills are domain-specific instruction packages, not executable authority.

The core skill interfaces live in `sovereign/skills/` and provide manifest
validation, discovery, loading, registration, resolution and bounded context
construction. Discovery is explicit: applications identify which skill roots
to scan rather than granting arbitrary directories implicit authority.

The repository maintains separate skill roots:

```text
skills/
  general-customer-service/
  e-commerce/
  travel-hotel-reservation/
  booking/
  bid-inquiry/

robotics/
  skills/
    environment-surveyor/
    skill-learner/
    skill-refiner/
    skill-composer/
    item-sorter/
    pcb-assembler/
    image-generator/
    3d-print-generator/
```

Each skill directory contains a `SKILL.md` definition with YAML frontmatter
and domain instructions. Robotics skills declare distinct `robotics.*`
domains. The skill definitions may guide interpretation and produce
structured proposals; they do not implement Python adapters, hardware
drivers, safety-rated systems or capability grants.

## 6. Robotics subsystem: `sovereign_robotics/`

The robotics package is an optional sibling extension. It consumes suitable
kernel contracts but keeps robotics-specific concerns outside `sovereign/`.

### 6.1 Temporal cycles

`sovereign_robotics/cycles/` provides nominal cycle definitions, phase
representations, coupling/synchronization primitives and coordination logic.
It separates nominal timing from measured observations. Coupling values are
analytical signals; they are not actuator commands.

The architecture supports nested temporal processes: higher-level task or
coordination cycles can operate at a different cadence from lower-level
control and actuator loops. The actual periods and scheduling guarantees are
deployment-specific. The current Python components do not claim hard
real-time scheduling.

### 6.2 KAIROS robotics telemetry

`sovereign_robotics/kairos/` contains phase estimation, telemetry, residual
analysis and anomaly-detection components. KAIROS can analyze observed
temporal relationships and deviations. It is an observability and
coordination aid, not an authorization system, actuator controller or
safety-rated interlock.

### 6.3 Sensors and actuators

`sovereign_robotics/sensors/` defines sensor interfaces, normalization and
registration. `sovereign_robotics/actuators/` defines actuator interfaces
and registration.

These abstractions establish software boundaries for device-specific
implementations. Their presence does not imply that production hardware
drivers or certified device integrations are included.

### 6.4 Safety validation

`sovereign_robotics/safety/` contains software-side command validation and
interlock abstractions. These checks are useful defense-in-depth but do not
replace independent hardware interlocks, safety-rated controllers, risk
assessment or applicable machinery/robotics standards.

No LLM, skill, KAIROS observation or ordinary Python validation routine may
be treated as the final physical safety authority.

### 6.5 Simulation demonstrator

`sovereign_robotics/simulation/` contains a dependency-free two-joint planar
arm demonstrator, kinematics, a simulated actuator-feedback path, a binary
gripper and a deterministic pick-and-place task. The KAIROS bridge derives
phase observations from measured simulated joint positions.

This is a software demonstrator. It does not provide collision physics,
hard-real-time control, production hardware drivers or a certified safety
system. See:

- `docs/robotics/TEMPORAL_FOUNDATION.md`
- `docs/robotics/INTERFACES_AND_SAFETY.md`
- `docs/robotics/PLANAR_ARM_SIMULATION.md`
- `docs/robotics/PROJECT_STATUS.md`

## 7. Ontology and reasoning subsystem: `sovereign_reasoning/`

`sovereign_reasoning/` is a portable sibling package with its own
`pyproject.toml`, README, architecture note, tests, example and MIT licence.
It is dependency-free by default and does not import or modify the core
execution kernel.

### 7.1 Native reasoning components

The package currently separates these responsibilities:

| Module | Responsibility |
|---|---|
| `core.py` | Immutable facts, positive rule representation, deterministic joins, fixpoint closure and derivation provenance |
| `expressions.py` | Finite-interpretation set semantics for the supported class-expression subset |
| `ontology.py` | Dependency-free ontology container and optional RDFLib/OWLAPY interoperability probes |
| `reasoning.py` | Reasoning-cycle facade |
| `meta_reasoning.py` | Supervisory assessment and recommendations |
| `runtime.py` | Synchronous composition of the reasoning and meta-reasoning cycles |
| `validation.py` | Explicit positive/negative fact-pair checks; not full Description Logic consistency |
| `kairos/adapter.py` | Host-driven due-time scheduling adapter |
| `llm/proposals.py` | Provider-neutral candidate ontology proposals and approval boundary |

The reasoning cycle computes a monotonic closure over asserted facts and
explicit positive rules. Derivations retain their rule identifiers and
premises. The meta-reasoning cycle assesses convergence and configured
resource/iteration limits and can recommend review. It does not silently
rewrite ontology facts or grant itself authority to mutate the ontology.

### 7.2 Formal scope and semantic limits

The native rule engine is a bounded Datalog-style positive-rule reasoner
using deterministic forward chaining. The class-expression evaluator
supports a selected subset over an explicitly supplied finite
interpretation, including named classes, intersection, union, complement,
existential restrictions and universal restrictions.

These are bounded implementation contracts, not a claim of complete OWL 2
DL reasoning or complete OWL 2 RL conformance. The finite interpretation
uses explicit finite-domain set semantics. The positive rule engine is
monotonic; it does not implement negation-as-failure or general
non-monotonic revision. Absence of a fact must not be interpreted as proof
of its negation in an open-world integration.

OWLAPY and RDFLib are optional interoperability dependencies. Their
installation does not silently upgrade the native engine into a complete
Description Logic reasoner. Owlready2 is not a dependency.

### 7.3 Twin cycles and KAIROS scheduling

The reasoning and meta-reasoning cycles are separate computational
responsibilities. The included runtime composes them synchronously. The
KAIROS adapter exposes host-driven due-time checks; the host supplies the
clock and owns scheduling, persistence, lifecycle and exception policy.
The adapter does not create background threads or timers and makes no
hard-real-time guarantee.

This reasoning scheduler is distinct from the robotics telemetry and
temporal components in `sovereign_robotics/kairos/`. They share the broader
temporal-coordination concept but are separate adapters and packages.

### 7.4 LLM boundary

An LLM may propose candidate facts or rules through the provider-neutral
proposal contract. The proposal is validated and must be explicitly approved
before it is applied. The subsystem does not call a model provider itself.
Ontology changes should be versioned and reviewed by the host application.

See `sovereign_reasoning/README.md` and
`sovereign_reasoning/ARCHITECTURE.md` for package-level usage and limits.

## 8. End-to-end execution lifecycle

A typical action-bearing workflow follows this sequence:

1. Receive and preserve the original request.
2. Normalize language and construct bounded request context.
3. Resolve the relevant domain skill, if any.
4. Obtain an interpretation or structured proposal from an optional model.
5. Validate the proposal against the expected schema and application policy.
6. Construct an execution plan with identity, contract and state references.
7. Check required capabilities and authorization.
8. Reserve resources where the operation requires them.
9. Revalidate state freshness and persist execution intent.
10. Dispatch only authorized actions to registered handlers.
11. Validate handler results and persist action outcomes.
12. Reconcile uncertain external outcomes where supported.
13. Return the recorded execution result, preserving failure and uncertainty.

Not every workflow needs an LLM, a skill, ontology reasoning or robotics.
Subsystems are invoked explicitly according to application requirements.

## 9. Trust boundaries and threat model

| Input or component | Treatment |
|---|---|
| User input and external content | Untrusted input |
| LLM output | Untrusted proposal |
| Skill instructions | Domain guidance, not permissions |
| Ontology proposal | Candidate knowledge requiring validation and approval |
| Registered capability definitions | Application-controlled authority catalogue |
| Policy and authorization | Deterministic execution gate |
| Handler response | Untrusted until contract/result validation |
| Durable local execution record | Authoritative record of what the local runtime recorded |
| Sensor observation | Measurement subject to validation, calibration and provenance |
| KAIROS analysis | Temporal telemetry, not safety authorization |

Security controls include schema validation, deny-by-default authorization,
restricted handler registration, secret separation, auditability and
explicit handling of unavailable providers and uncertain external outcomes.
See `THREAT_MODEL.md` for the repository threat model.

## 10. Dependencies and packaging

The root project targets Python 3.11+ and declares no mandatory runtime
dependencies. Optional development tools are declared in the `dev` extra.
The `reasoning-ontology` extra provides OWLAPY and RDFLib interoperability
dependencies.

The root Hatchling configuration packages `sovereign`,
`sovereign_robotics` and `sovereign_reasoning`. The reasoning subsystem also
has its own `pyproject.toml` and can be installed independently from its
directory. Optional dependencies should remain optional unless a subsystem
contract explicitly changes.

The root project currently declares a `sovereign` console-script entry
point. Confirm that its target exists and that the wheel is buildable before
relying on that command in a deployment. A source-tree test pass alone is
not proof of a clean wheel/sdist build or successful installation.

## 11. Verification strategy

Verification should be layered:

- Unit tests for core types, canonicalization, hashing, policy, planning,
  authorization, dispatch, persistence and recovery.
- Skill tests for manifest parsing, discovery, loading, context and proposal
  validation.
- Robotics tests for temporal primitives, sensor/actuator interfaces,
  software safety validation, KAIROS telemetry and simulation.
- Reasoning tests for rule closure, provenance, expression evaluation,
  validation, meta-reasoning, proposal approval and scheduling.
- Integration tests for provider-independent startup, deterministic
  workflows, optional subsystem isolation and failure handling.
- Packaging tests for wheel/sdist creation and clean installation in a fresh
  environment.

A release statement must distinguish source-level tests, static checks,
package-build verification and deployment-level hardware validation. Passing
software tests does not establish physical safety or production readiness.

## 12. Current scope and non-goals

The repository is an alpha implementation. Its architecture does not claim:

- Complete OWL 2 DL reasoning.
- Complete OWL 2 RL conformance.
- Distributed consensus or universal exactly-once execution.
- Hard-real-time scheduling.
- Production-ready hardware drivers for arbitrary robots.
- Certified or safety-rated physical interlocks.
- Collision-physics completeness in the planar-arm demonstrator.
- Unrestricted autonomous operation or model-controlled authorization.

These boundaries are intentional. The system favors explicit contracts,
inspectable state, bounded reasoning and independently enforceable
execution authority over implicit autonomy.

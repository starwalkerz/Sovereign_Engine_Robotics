
# Sovereign Engine Architecture

## 1. Purpose

Sovereign Engine is a deterministic execution kernel for bounded,
pluggable intelligence.

It separates reasoning and planning from authorization, state
validation, resource reservation and external action execution.

Language models are replaceable reasoning components. They do not
own execution state, authorize operations or directly mutate runtime
state.

## 2. Architectural principles

- Deterministic execution decisions.
- Explicit authorization boundaries.
- Capability-based action permissions.
- Immutable execution plans.
- State freshness validation.
- Durable execution and reservation records.
- Idempotency-aware external operations.
- Explicit failure and uncertainty states.
- Self-hosted models and integrations.
- No mandatory external runtime service.

## 3. Runtime layers

### Core

Provides canonical serialization, hashing and foundational types.

### Harness

Validates proposed execution plans, their status, action structure
and capability requirements.

### Planning

Produces an immutable execution plan containing:

- Plan identity.
- Task and execution identity.
- Expected state revision and hash.
- Contract identity and version.
- Proposed actions.
- Evidence references.
- Capability requirements.
- Validation status and violations.

### Authorization and reservations

Checks capabilities and reserves required resources before
execution.

Reservations have explicit lifecycle states and are reconciled
against the authoritative resource backend.

### Dispatcher

Routes authorized actions to registered execution handlers.

Handlers receive an explicit action context and idempotency key.

### Persistence

SQLite provides durable storage for:

- Execution runs.
- Individual action outcomes.
- Reservation state.
- Reservation transition events.

Database migrations are managed centrally.

### Recovery

Recovery inspects unfinished execution records and reconciles
reservation state with the backend.

Uncertain external action outcomes are not automatically replayed.

They require authoritative handler-level reconciliation.

## 4. Execution lifecycle

    Objective
        |
        v
    Planning
        |
        v
    Plan validation
        |
        v
    Authorization
        |
        v
    Resource reservation
        |
        v
    State freshness check
        |
        v
    Durable execution intent
        |
        v
    Action dispatch
        |
        v
    Durable action outcome
        |
        v
    Resource consumption
        |
        v
    Execution record

Any failed validation prevents dispatch.

Any uncertain external outcome remains explicitly unresolved.

## 5. Persistence and recovery

Execution intent is persisted before external dispatch.

Each action has its own durable record and idempotency key.

The runtime distinguishes:

- Pending actions.
- Running actions.
- Successful actions.
- Failed actions.
- Unknown outcomes.

The reservation manager persists transitions before making
external backend calls.

Recovery uses backend lookup and idempotent reconciliation
where supported.

SQLite durability does not provide distributed exactly-once
execution. External handlers must implement their own idempotency
and reconciliation contracts.

## 6. Model integration

Models may contribute:

- Interpretation.
- Classification.
- Planning proposals.
- Evidence analysis.
- Structured outputs.

Models do not independently determine:

- Authorization.
- Capability grants.
- Resource budgets.
- Execution status.
- Persistence transitions.
- Whether an external action succeeded.

These decisions belong to deterministic runtime components.

## 7. Extension points

The runtime is designed to accept replaceable implementations
of:

- Planning components.
- Model adapters.
- Action handlers.
- Capability evaluators.
- Resource backends.
- State freshness guards.
- Execution record sinks.

Integrations must respect the execution and persistence
contracts.

## 8. Alpha scope

The initial alpha prioritizes a working execution kernel,
durable local persistence, explicit authorization and
replaceable external integrations.

It does not claim distributed consensus, universal exactly-once
execution, production-grade high availability or unrestricted
autonomous operation.

## Robotics extension boundary

The `sovereign_robotics` package is a sibling of `sovereign`, not a replacement
for the execution kernel. It may consume trusted planning, authorization,
capability and journaling interfaces from `sovereign`, but the core engine does
not require robotics dependencies. Robotics-specific temporal primitives,
sensor normalization, actuator adapters, motion planning and simulation remain
in `sovereign_robotics`.

The initial temporal foundation lives in `sovereign_robotics/cycles/`. It
separates nominal cycle definitions from measured observations and treats
coupling values as analytical signals rather than actuator commands. KAIROS
may consume these observations for phase-aware telemetry analysis, but neither
KAIROS nor an LLM is an actuator authorization or physical safety mechanism.
See `docs/robotics/TEMPORAL_FOUNDATION.md` for the timestamp, phase and safety
contracts.


## Minimal robotics simulation

The initial executable demonstrator is a two-joint planar arm in
`sovereign_robotics/simulation/`. It exercises forward/inverse kinematics,
velocity-limited simulated actuator feedback, short-lived commands validated
by the robotics safety validator, a binary gripper and deterministic
pick-and-place. `PlanarArmKAIROSMonitor` converts measured joint positions to
KAIROS phase estimates and cycle observations. It is a software simulation
only: it does not implement collision physics, hard-real-time control,
hardware safety or production hardware drivers. See
`docs/robotics/PLANAR_ARM_SIMULATION.md`.

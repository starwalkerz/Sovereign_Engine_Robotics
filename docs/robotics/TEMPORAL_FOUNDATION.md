# Temporal Foundation

## Purpose

The temporal foundation provides deterministic, hardware-independent primitives
for describing recurring processes and evaluating phase relationships. It is
not a real-time scheduler, motor controller, safety controller, or actuator API.

## Core concepts

- **Cycle definition:** the nominal identity and expected frequency of a process.
- **Cycle observation:** a measured phase (and optional measured frequency) at a
  monotonic timestamp.
- **Coupling:** a declarative desired phase relationship between two cycles.
- **Synchronization rule:** a testable condition over two observations, including
  phase tolerance, freshness and minimum observation quality.
- **Coordinator:** an in-memory deterministic evaluator that produces snapshots.

Definitions and observations are intentionally separate. A nominal frequency
or target phase never establishes that a physical mechanism achieved that state.

## Time contract

All observation timestamps and evaluation times supplied to one coordinator
must use the same monotonic clock domain, expressed in seconds. They are not
Unix timestamps and must not be mixed with wall-clock time. Observations from
one cycle must arrive in non-decreasing timestamp order. Future observations
are rejected during snapshot evaluation.

## Phase convention

Phases are expressed in radians and normalized to `[0, 2*pi)`. Relative phase
errors use the shortest signed angular displacement in `[-pi, pi]`, with the
antipodal tie represented as `+pi`.

## Coupling and synchronization

A coupling term is a bounded Kuramoto-style analytical signal. It is not a
motor command, trajectory target, torque request, or authorization to move.
Synchronization evaluation reports whether a configured relative phase
relationship is currently satisfied by sufficiently fresh, sufficiently
high-quality observations.

## Safety and execution boundary

The coordinator does not schedule hard real-time work, guarantee deadlines,
perform collision checking, establish dynamic stability, or command hardware.
Physical execution must be handled by a separately supervised control layer
with independent watchdogs, command expiry, hardware limits, interlocks and
emergency-stop mechanisms. Loss or failure of this Python process must not
prevent the independent hardware safety path from stopping motion.

## Determinism

The primitives are pure or explicitly stateful in-memory calculations. They
accept timestamps as inputs rather than reading a global clock, making tests
repeatable and allowing simulation to control time. No external dependencies
are required by this package.

## KAIROS observation and analysis layer

The `sovereign_robotics.kairos` package adds a hardware-independent telemetry
analysis layer above the cycle primitives:

- `TelemetrySample` is an immutable normalized observation with a monotonic
  timestamp, source, quality, optional sequence number and optional estimated
  mechanical phase. `TelemetryBuffer` provides bounded per-cycle history.
- `EncoderPhaseEstimator` supports rotary encoder angle and approximately
  harmonic oscillation estimated from position plus velocity. Oscillation
  phase uses the model `x = centre + amplitude*cos(phase)` and
  `v = -amplitude*omega*sin(phase)`. Position alone is insufficient to
  disambiguate direction over an oscillation.
- `PhaseConditionedProfile` stores expected channel means and standard
  deviations over evenly spaced phase bins. `ResidualCalculator` interpolates
  between adjacent bins and compares observations at the measured phase.
- `AnomalyDetector` classifies residuals as normal, warning, critical or
  insufficient data. Optional absolute limits can be used where statistical
  variance is zero or an engineering limit is known.

### Estimation constraints

Encoder phase is derived from measured encoder state, not from wall-clock
elapsed time. Frequency is estimated from successive phase observations.
Sampling must satisfy the configured Nyquist bound (more than twice the
configured maximum mechanical frequency); phase jumps beyond the configured
frequency bound are rejected. This is a conservative software-side check, not
a substitute for sensor-specific anti-aliasing, encoder diagnostics or a
validated state estimator. The current estimator reports frequency magnitude;
it is not a signed velocity estimator.

### Baseline provenance

Phase-conditioned profiles are supplied explicitly. This implementation does
not silently train a baseline from live telemetry, label unverified data as
healthy, or adapt its own thresholds. Baseline creation, qualification,
versioning and approval are separate future capabilities. A production system
should retain provenance for the dataset, operating envelope, hardware
configuration and validation evidence used to create each profile.

### Safety boundary

KAIROS emits observations, residuals and anomaly classifications only. It does
not stop a motor, change a trajectory, authorize motion or directly command an
actuator. A safety supervisor may consume these reports under a separately
defined policy, but emergency-stop and protective functions must remain
independent and hardware-backed.

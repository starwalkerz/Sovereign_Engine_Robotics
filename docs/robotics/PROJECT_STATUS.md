# Sovereign Engine Robotics — Project Status

**Checkpoint:** planar-arm simulation milestone
**Repository version:** `0.1.0a1`
**Status:** core robotics demonstrator implemented; packaging and inherited
engine defects still require final verification.

This file is the handover reference. It records the repository state verified
from the current source archive and the work completed in this milestone.

## Architecture decisions (settled)

- `sovereign/` remains the general-purpose deterministic execution kernel.
- `sovereign_robotics/` is a sibling package; the base engine does not depend
  on ROS 2, a simulator, a GPU, a model provider or physical hardware.
- Intelligence may propose actions but cannot directly authorize or drive
  actuators.
- KAIROS observes measured temporal/phase behaviour; it is not an actuator
  scheduler or authority.
- Nominal cycle definitions and measured cycle observations remain distinct.
- Software safety checks are defense-in-depth only. Physical emergency stops,
  safety PLCs, drive-level limits, watchdogs and safe-torque-off must remain
  independent of Python, KAIROS and any model.
- Keep scope narrow. Do not add speculative abstractions, ROS 2, external
  simulators or training infrastructure as part of completing this alpha.

## Implemented packages

### Existing engine

The existing `sovereign/` package is preserved in this repository. It includes
the deterministic core, harness, planning, authorization, runtime, persistence,
recovery, model-provider interfaces, skills and related tests.

### Robotics foundation

- `sovereign_robotics/cycles/`: phase arithmetic, cycle definitions and
  observations, coupling, synchronization and in-memory coordination.
- `sovereign_robotics/kairos/`: telemetry buffers, encoder phase estimation,
  residual analysis and anomaly detection.
- `sovereign_robotics/sensors/`: sensor packet contracts, normalization and
  registry.
- `sovereign_robotics/actuators/`: joint limits, immutable command/feedback
  contracts and registry.
- `sovereign_robotics/safety/`: interlock state and fail-closed command
  validation.
- `sovereign_robotics/simulation/`: two-link planar kinematics, velocity-limited
  arm simulation, KAIROS bridge and deterministic pick-and-place.

### Demonstrator behaviour

The planar arm has shoulder and elbow revolute joints, configurable link
lengths, joint position/velocity limits, simulated actuator feedback and a
binary gripper. The pick-and-place sequence moves to a reachable source point,
closes the gripper, moves to a reachable destination and opens the gripper.
The command path validates command expiry, sequence, joint limits and
interlock state before simulated submission.

The KAIROS bridge derives joint phase from measured simulated encoder
positions and submits observations to `CycleCoordinator`.

This is not a physics engine or digital twin. There is no collision checking,
object geometry, contact-force model, gravity, slip, trajectory optimization,
acceleration/jerk/torque model, hard-real-time guarantee or hardware driver.

## Reproduction commands

Run from the repository root with Python 3.11 or newer:

```bash
python -m pytest tests/robotics -q
python -m pytest -q
python -m compileall -q sovereign sovereign_robotics tests
```

The robotics-only suite is the acceptance gate for the robotics package.
The full suite is also required for final integration, but its current
baseline includes inherited failures listed below.

## Verified test results for this checkpoint

- Robotics tests: **58 passed**.
- Full repository suite: **243 passed, 40 failed**.
- Python bytecode compilation: **passed**.
- Ruff, Hatchling and `build` were not installed in the verification
  environment. Wheel/sdist construction, editable installation, lint and
  static type checking therefore remain unverified.

The full-suite count is from the uploaded checkpoint after the planar-arm
implementation. The 40 failing tests are outside `tests/robotics/`.

## Known inherited failures (40)

These were present in the uploaded source before the new simulation tests were
added. They have not been changed as part of the robotics milestone.

| Area | Failures | Observed issue |
|---|---:|---|
| Skill loading | 1 | Skill context/domain mismatch |
| Harness authorization | 5 | `Err` object passed to code expecting a sized value |
| Harness execution | 6 | Parser failures / unexpected `TypeError` and downstream expectation mismatches |
| Harness planning | 8 | Same `Err`/length handling failure and resulting planning failures |
| Durable reservations | 8 | SHA-256 receives a non-buffer value; one schema migration expectation differs |
| Execution journal | 1 | `SQLiteExecutionJournal.skip_pending_actions` is missing |
| Runtime | 5 | Reservation/planning path fails with `Err` length handling |
| SQLite store | 1 | Migration test expects fewer schema versions than are present |
| Reservation integrity | 5 | SHA-256 receives a non-buffer value |

Do not silently treat these as robotics regressions. Fix them only if they
block package installation, core startup, or the required robotics integration.
If they are fixed, rerun the complete suite and update this table with the
actual result.

## Remaining completion work

1. Verify package installation and wheel/sdist contents once Hatchling/build
   tooling is available.
2. Run the full suite again after packaging verification.
3. Review README and architecture documentation for consistency with the
   actual package.
4. Keep any remaining inherited failures explicitly documented; do not broaden
   the robotics scope to chase unrelated refactors.
5. Produce a final release ZIP and update this status file with its exact test
   and packaging results.

## Handover instructions

Start from this file. The next implementation step is packaging and final
integration verification, not another architecture redesign.

The expected narrow acceptance criteria are:

- both `sovereign` and `sovereign_robotics` are included in the distribution;
- importing and running the robotics simulation requires no model provider,
  ROS 2, external simulator or GPU;
- forward/inverse kinematics work for reachable targets and reject
  unreachable targets;
- joint limits, command expiry and software interlocks reject invalid motion;
- the deterministic pick-and-place task completes for reachable test points;
- KAIROS observes measured joint phase without issuing actuator commands;
- all robotics tests pass;
- inherited engine failures remain clearly identified and are not misreported
  as passing.

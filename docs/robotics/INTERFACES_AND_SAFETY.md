# Robotics Interfaces and Safety Boundary

This document describes the initial hardware-independent sensor, actuator and
command-validation contracts. They are software interfaces, not a claim of
functional safety certification or hard-real-time performance.

## Sensor path

```text
Sensor adapter
    -> SensorPacket (raw values, units, frame, timestamp, sequence, quality)
    -> SensorNormalizer (unit conversion + strict frame check)
    -> SensorRegistry (identity + monotonic ordering)
    -> NormalizedSensorSample
    -> KAIROS TelemetrySample
```

Sensor timestamps must be non-decreasing within a sensor and must use a
consistent monotonic clock domain. Cross-sensor timestamp comparisons require
an adapter that provides a synchronized clock domain; the registry does not
synchronize clocks.

The initial normalizer supports an explicit, small unit-conversion table. It
rejects undeclared channels, incorrect source units, low-quality samples and
frame mismatches. It does not relabel coordinate frames or invent transforms.
A future transform subsystem must use explicit, calibrated transforms and
carry transform provenance.

## Actuator path

`ActuatorCommand` is an immutable proposal containing target positions,
optional target velocities, sequence, issue time and expiry time. An actuator
adapter exposes capabilities and feedback, but registration in
`ActuatorRegistry` does not authorize or submit commands.

The actuator interface is intentionally not wired to the planner or LLM.
Physical submission will require a separately designed command gateway and
hardware-specific safety integration.

## Software command validation

`ActuatorSafetyValidator` checks:

- actuator identity;
- command issue time, expiry and validity duration;
- actuator command timeout;
- fresh and permissive interlock state;
- emergency-stop, guard and hardware-health flags;
- known joints and configured position/velocity limits;
- strictly increasing accepted command sequence numbers.

Rejected commands do not advance the accepted sequence counter. Sequence
reset is only intended during an externally supervised re-arm procedure.

## Non-negotiable physical safety boundary

These Python checks are defense-in-depth only. They are not safety-rated,
independent hardware interlocks and must never be treated as a substitute for
an emergency-stop circuit, safety PLC, drive-level limits, watchdog, safe torque
off, guarding, risk assessment or applicable machinery standards.

A production robot must remain safe if Python, KAIROS, ROS 2, the operating
system, the network, a model provider or the application process stalls or
fails. The emergency-stop path and safety-rated motion inhibition must be
implemented and validated independently of this repository's application
runtime.

## Current limitations

- Synchronous `Sensor.read()` is an adapter contract, not a real-time guarantee.
- Sensor clock synchronization is not implemented.
- Coordinate transforms are rejected unless the packet already uses the
  configured canonical frame.
- Actuator adapters have no production hardware implementation.
- The safety validator does not submit commands and is not a certified safety
  controller.
- Joint position and velocity limits do not yet include acceleration,
  jerk, torque, workspace collision or dynamic stability constraints.

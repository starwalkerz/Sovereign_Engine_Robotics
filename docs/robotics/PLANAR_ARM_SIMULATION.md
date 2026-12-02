# Minimal Planar Arm Demonstrator

## Purpose

The first executable robotics demonstrator is a dependency-free, two-joint
planar arm. It validates the existing sensor/actuator/safety/temporal
architecture through a small deterministic task without requiring ROS 2,
Gazebo, MuJoCo, a GPU, an LLM provider or physical hardware.

## Components

- `kinematics.py`: pure forward and inverse kinematics for a two-link arm,
  with elbow-up and elbow-down inverse solutions.
- `planar_arm.py`: velocity-limited joint simulation, joint bounds, immutable
  actuator feedback, expiring commands and the existing safety validator.
- `kairos_bridge.py`: converts measured simulated encoder positions into
  KAIROS phase estimates and `CycleCoordinator` observations.
- `pick_place.py`: a deterministic binary-gripper pick-and-place sequence.

Joint positions and velocities are expressed in radians and radians per
second. Cartesian positions use the same length unit as the configured link
lengths.

## Example

```python
from sovereign_robotics.simulation import (
    SimulatedPlanarArm,
    execute_pick_and_place,
)

arm = SimulatedPlanarArm(upper_link=1.0, forearm_link=1.0)
result = execute_pick_and_place(
    arm,
    pick=(1.0, 1.0),
    place=(0.0, 2.0),
)

assert result.completed
```

The example is intentionally deterministic. The gripper is represented as an
open/closed state; the simulator does not model object geometry, contact,
forces, gravity, slip, obstacles, self-collision, torque, acceleration or
jerk. The arm is not a physics simulator and does not establish that a real
robot can safely perform the same motion.

## Command and safety path

The `move_to` path creates a short-lived `ActuatorCommand`, validates it with
`ActuatorSafetyValidator`, and only then submits it to the simulator. The
simulator advances joint positions under configured velocity limits and
returns `ActuatorFeedback`. Joint position limits are checked both when
commands are proposed and when the simulator accepts a target.

An asserted emergency stop, disabled actuator system, open guard, unhealthy
hardware state, stale interlock state, invalid target or expired command
causes the software validator to reject motion. The simulator does not provide
a safety-rated stop circuit or any hardware safety function.

Direct use of the low-level actuator `submit` method is an adapter operation,
not an authorization boundary. Applications should use the validated motion
path or an independently supervised command gateway.

## KAIROS observation

`PlanarArmKAIROSMonitor` reads actuator feedback; it does not issue commands.
It estimates each joint's angular phase from measured position and passes the
resulting observations to `CycleCoordinator`. Nominal frequencies are declared
configuration, while phase is derived from the observed encoder position.
The resulting snapshot reports observation freshness and phase state.

A joint angle is only a useful recurring phase coordinate when the motion
being analyzed is meaningfully cyclic. The monitor does not infer a periodic
motion model from a single position sample.

## Limitations

This demonstrator is a software integration test. It is not a digital twin,
collision checker, trajectory optimizer, real-time controller, hardware
adapter or safety certification. A physical implementation requires
independent drive limits, watchdogs, emergency-stop hardware, safety-rated
motion inhibition, calibrated sensing, risk assessment and validation under
the applicable machinery standards.

"""Velocity-limited planar arm simulator using the existing actuator contracts."""

from __future__ import annotations

import math
from dataclasses import dataclass

from sovereign_robotics.actuators.interfaces import (
    ActuatorCapabilities,
    ActuatorCommand,
    ActuatorFeedback,
    JointLimits,
)
from sovereign_robotics.safety.interlocks import SafetyInterlockState
from sovereign_robotics.safety.validation import (
    ActuatorSafetyValidator,
    SafetyDecision,
)
from sovereign_robotics.simulation.kinematics import (
    ElbowBranch,
    PlanarArmKinematics,
    PlanarJointAngles,
)


@dataclass(frozen=True, slots=True)
class MoveResult:
    reached: bool
    steps: int
    timestamp: float
    feedback: ActuatorFeedback
    decision: SafetyDecision | None = None


class SimulatedPlanarArm:
    """A deterministic two-joint arm with a binary simulated gripper.

    This is a functional software simulation, not a physics engine. Motion is
    velocity-limited and joint bounds are enforced. No hardware is contacted.
    """

    def __init__(
        self,
        *,
        upper_link: float = 1.0,
        forearm_link: float = 1.0,
        shoulder_limits: JointLimits = JointLimits(-math.pi, math.pi, 2.0),
        elbow_limits: JointLimits = JointLimits(-math.pi, math.pi, 2.0),
        initial_joints: PlanarJointAngles = PlanarJointAngles(0.0, 0.0),
        actuator_id: str = "planar-arm",
        command_timeout_s: float = 0.1,
        maximum_interlock_age_s: float = 0.05,
    ) -> None:
        self.kinematics = PlanarArmKinematics(upper_link, forearm_link)
        self.capabilities = ActuatorCapabilities(
            actuator_id=actuator_id,
            joints={"shoulder": shoulder_limits, "elbow": elbow_limits},
            command_timeout_s=command_timeout_s,
        )
        self.actuator_id = actuator_id
        self._positions = {
            "shoulder": initial_joints.shoulder,
            "elbow": initial_joints.elbow,
        }
        self._velocities = {"shoulder": 0.0, "elbow": 0.0}
        self._target = dict(self._positions)
        self._target_velocity: dict[str, float] = {}
        self._pending: ActuatorCommand | None = None
        self._sequence = 0
        self._timestamp = 0.0
        self._gripper_closed = False
        self._validator = ActuatorSafetyValidator(
            maximum_interlock_age_s=maximum_interlock_age_s
        )
        self._interlocks = SafetyInterlockState(
            timestamp=0.0,
            enabled=True,
            emergency_stop_asserted=False,
            guards_closed=True,
            hardware_healthy=True,
        )
        self._external_interlocks = False
        self._last_decision: SafetyDecision | None = None
        self._check_joint_limits(self._positions)

    @property
    def gripper_closed(self) -> bool:
        return self._gripper_closed

    @property
    def feedback(self) -> ActuatorFeedback:
        return ActuatorFeedback(
            actuator_id=self.actuator_id,
            timestamp=self._timestamp,
            positions=self._positions,
            velocities=self._velocities,
            healthy=True,
        )

    @property
    def joints(self) -> PlanarJointAngles:
        return PlanarJointAngles(
            shoulder=self._positions["shoulder"],
            elbow=self._positions["elbow"],
        )

    @property
    def end_effector(self) -> tuple[float, float]:
        return self.kinematics.forward(self.joints)

    @property
    def last_safety_decision(self) -> SafetyDecision | None:
        return self._last_decision

    def read_feedback(self) -> ActuatorFeedback:
        return self.feedback

    def set_interlocks(self, state: SafetyInterlockState) -> None:
        self._interlocks = state
        self._external_interlocks = True

    def set_gripper(self, *, closed: bool) -> None:
        self._gripper_closed = bool(closed)

    def submit(self, command: ActuatorCommand) -> None:
        if command.actuator_id != self.actuator_id:
            raise ValueError("command actuator identity mismatch")
        if set(command.target_positions) != {"shoulder", "elbow"}:
            raise ValueError("a planar arm command must target both joints")
        self._check_joint_limits(command.target_positions)
        self._pending = command
        self._target = dict(command.target_positions)
        self._target_velocity = dict(command.target_velocities)

    def step(self, dt: float, *, timestamp: float | None = None) -> ActuatorFeedback:
        if not math.isfinite(dt) or dt <= 0:
            raise ValueError("dt must be finite and positive")
        next_time = self._timestamp + dt if timestamp is None else timestamp
        if not math.isfinite(next_time) or next_time <= self._timestamp:
            raise ValueError("step timestamp must be finite and increasing")
        if self._pending is not None and next_time >= self._pending.expires_at:
            self._pending = None
            self._target = dict(self._positions)
            self._target_velocity = {}
            raise TimeoutError("simulated actuator command expired before completion")

        for joint, limits in self.capabilities.joints.items():
            error = self._target[joint] - self._positions[joint]
            speed = min(
                limits.velocity_max,
                self._target_velocity.get(joint, limits.velocity_max),
            )
            delta = max(-speed * dt, min(speed * dt, error))
            self._positions[joint] += delta
            self._velocities[joint] = delta / dt
            if math.isclose(self._positions[joint], self._target[joint], abs_tol=1e-12):
                self._positions[joint] = self._target[joint]
                self._velocities[joint] = 0.0

        self._timestamp = next_time
        if self._positions == self._target:
            self._pending = None
        return self.feedback

    def command_joint_targets(
        self,
        targets: PlanarJointAngles,
        *,
        now: float,
        dt: float = 0.01,
        interlocks: SafetyInterlockState | None = None,
    ) -> SafetyDecision:
        if not math.isfinite(now) or now < self._timestamp:
            raise ValueError("command time must be finite and not precede simulator time")
        if not math.isfinite(dt) or dt <= 0:
            raise ValueError("dt must be finite and positive")
        positions = {"shoulder": targets.shoulder, "elbow": targets.elbow}
        self._check_joint_limits(positions)
        self._sequence += 1
        if interlocks is not None:
            interlock_state = interlocks
        elif self._external_interlocks:
            interlock_state = self._interlocks
        else:
            interlock_state = SafetyInterlockState(
                timestamp=now,
                enabled=True,
                emergency_stop_asserted=False,
                guards_closed=True,
                hardware_healthy=True,
            )
        timeout = self.capabilities.command_timeout_s
        if dt >= timeout * 0.9:
            raise ValueError("dt must be shorter than the actuator command validity window")
        command = ActuatorCommand(
            actuator_id=self.actuator_id,
            command_id=f"{self.actuator_id}-{self._sequence}",
            issued_at=now,
            expires_at=now + timeout * 0.9,
            sequence=self._sequence,
            target_positions=positions,
            target_velocities={},
            source="deterministic-planar-simulator",
        )
        decision = self._validator.validate(
            command,
            self.capabilities,
            interlock_state,
            now=now,
        )
        self._last_decision = decision
        if not decision.accepted:
            return decision
        if interlocks is not None:
            self.set_interlocks(interlock_state)
        elif not self._external_interlocks:
            self._interlocks = interlock_state
        self.submit(command)
        self.step(dt, timestamp=now + dt)
        return decision

    def move_to(
        self,
        targets: PlanarJointAngles,
        *,
        start_time: float | None = None,
        dt: float = 0.01,
        tolerance: float = 1e-4,
        max_steps: int = 10_000,
    ) -> MoveResult:
        if not math.isfinite(tolerance) or tolerance <= 0:
            raise ValueError("tolerance must be finite and positive")
        if max_steps < 1:
            raise ValueError("max_steps must be positive")
        now = self._timestamp if start_time is None else start_time
        if not math.isfinite(now) or now < self._timestamp:
            raise ValueError("start_time must not precede simulator time")
        for index in range(1, max_steps + 1):
            decision = self.command_joint_targets(targets, now=now, dt=dt)
            if not decision.accepted:
                return MoveResult(False, index - 1, self._timestamp, self.feedback, decision)
            now += dt
            if (
                abs(self._positions["shoulder"] - targets.shoulder) <= tolerance
                and abs(self._positions["elbow"] - targets.elbow) <= tolerance
            ):
                return MoveResult(True, index, self._timestamp, self.feedback, decision)
        return MoveResult(False, max_steps, self._timestamp, self.feedback, self._last_decision)

    def move_to_xy(
        self,
        x: float,
        y: float,
        *,
        branch: ElbowBranch = ElbowBranch.DOWN,
        dt: float = 0.01,
        tolerance: float = 1e-4,
        max_steps: int = 10_000,
    ) -> MoveResult:
        targets = self.kinematics.inverse(x, y, branch=branch)
        return self.move_to(
            targets,
            dt=dt,
            tolerance=tolerance,
            max_steps=max_steps,
        )

    def _check_joint_limits(self, positions: dict[str, float]) -> None:
        for name, value in positions.items():
            limits = self.capabilities.joints.get(name)
            if limits is None:
                raise ValueError(f"unknown joint: {name}")
            if not math.isfinite(value):
                raise ValueError(f"joint {name} target must be finite")
            if not limits.position_min <= value <= limits.position_max:
                raise ValueError(f"joint {name} target exceeds position limits")

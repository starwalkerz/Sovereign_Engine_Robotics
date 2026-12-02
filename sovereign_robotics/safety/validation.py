"""Deterministic, fail-closed validation of proposed actuator commands.

This module returns a decision only. It does not call an actuator, replace a
hardware safety controller, or implement an emergency-stop circuit.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum

from sovereign_robotics.actuators.interfaces import ActuatorCapabilities, ActuatorCommand
from sovereign_robotics.safety.interlocks import SafetyInterlockState


class SafetyDecisionStatus(StrEnum):
    ACCEPTED = "accepted"
    REJECTED = "rejected"


@dataclass(frozen=True, slots=True)
class SafetyDecision:
    status: SafetyDecisionStatus
    actuator_id: str
    command_id: str
    reasons: tuple[str, ...]

    @property
    def accepted(self) -> bool:
        return self.status is SafetyDecisionStatus.ACCEPTED


class ActuatorSafetyValidator:
    """Validate command freshness, joint bounds, and current interlocks."""

    def __init__(self, *, maximum_interlock_age_s: float = 0.05, future_tolerance_s: float = 0.001) -> None:
        if not math.isfinite(maximum_interlock_age_s) or maximum_interlock_age_s < 0:
            raise ValueError("maximum_interlock_age_s must be finite and non-negative")
        if not math.isfinite(future_tolerance_s) or future_tolerance_s < 0:
            raise ValueError("future_tolerance_s must be finite and non-negative")
        self.maximum_interlock_age_s = maximum_interlock_age_s
        self.future_tolerance_s = future_tolerance_s
        self._last_sequence: dict[str, int] = {}

    def validate(
        self,
        command: ActuatorCommand,
        capabilities: ActuatorCapabilities,
        interlocks: SafetyInterlockState,
        *,
        now: float,
    ) -> SafetyDecision:
        if not math.isfinite(now) or now < 0:
            raise ValueError("now must be finite and non-negative")
        reasons: list[str] = []
        if command.actuator_id != capabilities.actuator_id:
            reasons.append("actuator identity mismatch")
        if now < command.issued_at - self.future_tolerance_s:
            reasons.append("command issue time is in the future")
        if now >= command.expires_at:
            reasons.append("command has expired")
        if now - command.issued_at > capabilities.command_timeout_s:
            reasons.append("command issue time exceeds actuator timeout")
        if command.expires_at - command.issued_at > capabilities.command_timeout_s:
            reasons.append("command validity exceeds actuator timeout")
        if now - interlocks.timestamp > self.maximum_interlock_age_s:
            reasons.append("safety interlock state is stale")
        if interlocks.timestamp > now + self.future_tolerance_s:
            reasons.append("safety interlock timestamp is in the future")
        if not interlocks.enabled:
            reasons.append("actuator system is not enabled")
        if interlocks.emergency_stop_asserted:
            reasons.append("emergency stop is asserted")
        if not interlocks.guards_closed:
            reasons.append("safety guards are not confirmed closed")
        if not interlocks.hardware_healthy:
            reasons.append("hardware health is not confirmed")

        unknown_joints = set(command.target_positions) - set(capabilities.joints)
        if unknown_joints:
            reasons.append(f"unknown joints: {sorted(unknown_joints)}")
        for joint, target in command.target_positions.items():
            limits = capabilities.joints.get(joint)
            if limits is None:
                continue
            if not limits.position_min <= target <= limits.position_max:
                reasons.append(f"position limit exceeded for joint {joint!r}")
        for joint, velocity in command.target_velocities.items():
            limits = capabilities.joints.get(joint)
            if limits is None:
                reasons.append(f"velocity supplied for unknown joint {joint!r}")
            elif abs(velocity) > limits.velocity_max:
                reasons.append(f"velocity limit exceeded for joint {joint!r}")

        previous_sequence = self._last_sequence.get(command.actuator_id)
        if previous_sequence is not None and command.sequence <= previous_sequence:
            reasons.append("command sequence is not strictly increasing")

        accepted = not reasons
        if accepted:
            self._last_sequence[command.actuator_id] = command.sequence
        return SafetyDecision(
            status=SafetyDecisionStatus.ACCEPTED if accepted else SafetyDecisionStatus.REJECTED,
            actuator_id=command.actuator_id,
            command_id=command.command_id,
            reasons=tuple(reasons),
        )

    def reset_sequence(self, actuator_id: str) -> None:
        """Reset sequence tracking only during an externally supervised re-arm."""
        self._last_sequence.pop(actuator_id, None)

from __future__ import annotations

from sovereign_robotics.actuators import ActuatorCapabilities, ActuatorCommand, JointLimits
from sovereign_robotics.safety import (
    ActuatorSafetyValidator,
    SafetyDecisionStatus,
    SafetyInterlockState,
)


def setup_objects(sequence: int = 1):
    capabilities = ActuatorCapabilities(
        actuator_id="arm",
        joints={"shoulder": JointLimits(-1.0, 1.0, 2.0)},
        command_timeout_s=0.1,
    )
    command = ActuatorCommand(
        actuator_id="arm", command_id=f"cmd-{sequence}", issued_at=1.0,
        expires_at=1.05, sequence=sequence,
        target_positions={"shoulder": 0.5},
        target_velocities={"shoulder": 1.0}, source="planner",
    )
    interlocks = SafetyInterlockState(
        timestamp=1.0, enabled=True, emergency_stop_asserted=False,
        guards_closed=True, hardware_healthy=True,
    )
    return command, capabilities, interlocks


def test_valid_command_is_accepted_without_actuation() -> None:
    command, capabilities, interlocks = setup_objects()
    decision = ActuatorSafetyValidator().validate(
        command, capabilities, interlocks, now=1.01
    )
    assert decision.status is SafetyDecisionStatus.ACCEPTED
    assert decision.accepted


def test_rejects_emergency_stop_and_open_guard() -> None:
    command, capabilities, interlocks = setup_objects()
    validator = ActuatorSafetyValidator()
    stopped = SafetyInterlockState(1.0, True, True, True, True)
    decision = validator.validate(command, capabilities, stopped, now=1.01)
    assert not decision.accepted
    assert "emergency stop is asserted" in decision.reasons
    opened = SafetyInterlockState(1.0, True, False, False, True)
    decision = validator.validate(command, capabilities, opened, now=1.01)
    assert "safety guards are not confirmed closed" in decision.reasons


def test_rejects_joint_limits_unknown_joint_and_velocity_limit() -> None:
    command, capabilities, interlocks = setup_objects()
    validator = ActuatorSafetyValidator()
    bad_position = ActuatorCommand(
        "arm", "bad-pos", 1, 1.05, 1, {"shoulder": 1.5}, {}, "planner"
    )
    decision = validator.validate(bad_position, capabilities, interlocks, now=1.01)
    assert any("position limit" in reason for reason in decision.reasons)
    bad_velocity = ActuatorCommand(
        "arm", "bad-vel", 1, 1.05, 1, {"shoulder": 0.5},
        {"shoulder": 3.0}, "planner"
    )
    decision = validator.validate(bad_velocity, capabilities, interlocks, now=1.01)
    assert any("velocity limit" in reason for reason in decision.reasons)
    unknown = ActuatorCommand(
        "arm", "unknown", 1, 1.05, 1, {"wrist": 0.5}, {}, "planner"
    )
    decision = validator.validate(unknown, capabilities, interlocks, now=1.01)
    assert any("unknown joints" in reason for reason in decision.reasons)


def test_rejects_expired_stale_interlock_and_old_command() -> None:
    command, capabilities, interlocks = setup_objects()
    validator = ActuatorSafetyValidator(maximum_interlock_age_s=0.02)
    expired = validator.validate(command, capabilities, interlocks, now=1.05)
    assert "command has expired" in expired.reasons
    stale_interlocks = SafetyInterlockState(0.5, True, False, True, True)
    stale = validator.validate(command, capabilities, stale_interlocks, now=1.01)
    assert "safety interlock state is stale" in stale.reasons
    old = validator.validate(command, capabilities, interlocks, now=1.2)
    assert "command has expired" in old.reasons


def test_rejects_replayed_sequence_but_allows_next_sequence() -> None:
    validator = ActuatorSafetyValidator()
    command, capabilities, interlocks = setup_objects(1)
    first = validator.validate(command, capabilities, interlocks, now=1.01)
    assert first.accepted
    replay = validator.validate(command, capabilities, interlocks, now=1.01)
    assert "command sequence is not strictly increasing" in replay.reasons
    next_command, _, _ = setup_objects(2)
    assert validator.validate(next_command, capabilities, interlocks, now=1.01).accepted

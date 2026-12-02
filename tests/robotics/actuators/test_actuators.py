from __future__ import annotations

import pytest

from sovereign_robotics.actuators import (
    ActuatorCapabilities,
    ActuatorCommand,
    ActuatorRegistry,
    JointLimits,
)


class FakeActuator:
    actuator_id = "arm"
    capabilities = ActuatorCapabilities(
        actuator_id="arm", joints={"shoulder": JointLimits(-1.0, 1.0, 2.0)}
    )

    def submit(self, command: ActuatorCommand) -> None:
        raise AssertionError("registry must not submit commands")

    def read_feedback(self):
        raise AssertionError("registry must not read hardware")


def test_command_is_immutable_and_validated() -> None:
    targets = {"shoulder": 0.5}
    command = ActuatorCommand(
        actuator_id="arm", command_id="cmd-1", issued_at=1.0,
        expires_at=1.05, sequence=1, target_positions=targets,
        target_velocities={"shoulder": 0.2}, source="test",
    )
    targets["shoulder"] = 100.0
    assert command.target_positions["shoulder"] == 0.5
    with pytest.raises(TypeError):
        command.target_positions["shoulder"] = 0.0


def test_command_rejects_empty_positions_and_bad_velocity_joint() -> None:
    with pytest.raises(ValueError, match="at least one"):
        ActuatorCommand("arm", "x", 1, 2, 1, {}, {}, "test")
    with pytest.raises(ValueError, match="correspond"):
        ActuatorCommand("arm", "x", 1, 2, 1, {"a": 0}, {"b": 1}, "test")


def test_registry_does_not_execute_commands() -> None:
    registry = ActuatorRegistry()
    actuator = FakeActuator()
    registry.register(actuator)
    assert registry.get("arm") is actuator
    assert registry.actuator_ids == ("arm",)
    with pytest.raises(ValueError, match="already registered"):
        registry.register(actuator)

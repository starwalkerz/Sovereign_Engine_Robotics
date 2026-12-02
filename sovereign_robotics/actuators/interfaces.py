"""Hardware-independent actuator contracts and command data structures."""

from __future__ import annotations

import math
from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping, Protocol, runtime_checkable


@dataclass(frozen=True, slots=True)
class JointLimits:
    position_min: float
    position_max: float
    velocity_max: float

    def __post_init__(self) -> None:
        values = (self.position_min, self.position_max, self.velocity_max)
        if not all(math.isfinite(value) for value in values):
            raise ValueError("joint limits must be finite")
        if self.position_min >= self.position_max or self.velocity_max <= 0:
            raise ValueError("invalid joint limits")


@dataclass(frozen=True, slots=True)
class ActuatorCapabilities:
    actuator_id: str
    joints: Mapping[str, JointLimits]
    command_timeout_s: float = 0.1

    def __post_init__(self) -> None:
        if not self.actuator_id.strip() or not self.joints:
            raise ValueError("actuator_id and at least one joint are required")
        if not math.isfinite(self.command_timeout_s) or self.command_timeout_s <= 0:
            raise ValueError("command_timeout_s must be finite and positive")
        joints = dict(self.joints)
        if any(not name.strip() for name in joints):
            raise ValueError("joint names must not be empty")
        object.__setattr__(self, "joints", MappingProxyType(joints))


@dataclass(frozen=True, slots=True)
class ActuatorCommand:
    actuator_id: str
    command_id: str
    issued_at: float
    expires_at: float
    sequence: int
    target_positions: Mapping[str, float]
    target_velocities: Mapping[str, float]
    source: str

    def __post_init__(self) -> None:
        if not self.actuator_id.strip() or not self.command_id.strip() or not self.source.strip():
            raise ValueError("actuator_id, command_id and source must not be empty")
        if not math.isfinite(self.issued_at) or not math.isfinite(self.expires_at):
            raise ValueError("command timestamps must be finite")
        if self.issued_at < 0 or self.expires_at <= self.issued_at:
            raise ValueError("command expiry must be after its non-negative issue time")
        if self.sequence < 0:
            raise ValueError("sequence must be non-negative")
        positions = _validated_targets(self.target_positions, "position")
        velocities = _validated_targets(self.target_velocities, "velocity")
        if not positions:
            raise ValueError("at least one target position is required")
        if not set(velocities).issubset(positions):
            raise ValueError("velocity targets must correspond to commanded joints")
        object.__setattr__(self, "target_positions", MappingProxyType(positions))
        object.__setattr__(self, "target_velocities", MappingProxyType(velocities))


@dataclass(frozen=True, slots=True)
class ActuatorFeedback:
    actuator_id: str
    timestamp: float
    positions: Mapping[str, float]
    velocities: Mapping[str, float]
    healthy: bool
    fault_codes: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.actuator_id.strip() or not math.isfinite(self.timestamp) or self.timestamp < 0:
            raise ValueError("invalid actuator feedback identity or timestamp")
        object.__setattr__(self, "positions", MappingProxyType(_validated_targets(self.positions, "position")))
        object.__setattr__(self, "velocities", MappingProxyType(_validated_targets(self.velocities, "velocity")))
        object.__setattr__(self, "fault_codes", tuple(self.fault_codes))


@runtime_checkable
class Actuator(Protocol):
    """Adapter contract. Hardware execution must be guarded externally."""

    @property
    def actuator_id(self) -> str: ...

    @property
    def capabilities(self) -> ActuatorCapabilities: ...

    def submit(self, command: ActuatorCommand) -> None: ...

    def read_feedback(self) -> ActuatorFeedback: ...


def _validated_targets(values: Mapping[str, float], label: str) -> dict[str, float]:
    result: dict[str, float] = {}
    for name, value in values.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"{label} target names must be non-empty strings")
        number = float(value)
        if not math.isfinite(number):
            raise ValueError(f"{label} target for {name!r} must be finite")
        result[name] = number
    return result

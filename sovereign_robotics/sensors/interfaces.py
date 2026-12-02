"""Hardware-independent sensor contracts.

Sensor implementations may wrap hardware, ROS 2, simulation, or replay. The
core package only depends on the immutable packet contract and ``Sensor``
protocol; implementations must document their timestamp clock domain.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Mapping, Protocol, runtime_checkable


@dataclass(frozen=True, slots=True)
class SensorPacket:
    """Raw sensor packet before unit and frame normalization."""

    sensor_id: str
    timestamp: float
    values: Mapping[str, float]
    units: Mapping[str, str]
    frame_id: str
    sequence: int | None = None
    quality: float = 1.0

    def __post_init__(self) -> None:
        if not self.sensor_id.strip() or not self.frame_id.strip():
            raise ValueError("sensor_id and frame_id must not be empty")
        if not math.isfinite(self.timestamp) or self.timestamp < 0:
            raise ValueError("timestamp must be finite and non-negative")
        if self.sequence is not None and self.sequence < 0:
            raise ValueError("sequence must be non-negative")
        if not math.isfinite(self.quality) or not 0.0 <= self.quality <= 1.0:
            raise ValueError("quality must be between zero and one")
        values: dict[str, float] = {}
        for name, value in self.values.items():
            if not isinstance(name, str) or not name.strip():
                raise ValueError("channel names must be non-empty strings")
            number = float(value)
            if not math.isfinite(number):
                raise ValueError(f"value for channel {name!r} must be finite")
            values[name] = number
        units = dict(self.units)
        if set(units) != set(values):
            raise ValueError("every value must have exactly one declared unit")
        if any(not isinstance(unit, str) or not unit.strip() for unit in units.values()):
            raise ValueError("units must be non-empty strings")
        object.__setattr__(self, "values", MappingProxyType(values))
        object.__setattr__(self, "units", MappingProxyType(units))


@runtime_checkable
class Sensor(Protocol):
    """Minimal synchronous sensor contract.

    ``read`` must return promptly or be called from an adapter-owned worker.
    Hard real-time acquisition is outside this Python interface.
    """

    @property
    def sensor_id(self) -> str: ...

    def read(self) -> SensorPacket: ...


@dataclass(frozen=True, slots=True)
class SensorChannelConfig:
    """Expected source unit and canonical unit for one named channel."""

    source_unit: str
    canonical_unit: str

    def __post_init__(self) -> None:
        if not self.source_unit.strip() or not self.canonical_unit.strip():
            raise ValueError("source_unit and canonical_unit must not be empty")


@dataclass(frozen=True, slots=True)
class SensorConfig:
    """Normalization contract for one registered sensor."""

    sensor_id: str
    channels: Mapping[str, SensorChannelConfig]
    canonical_frame_id: str
    required_channels: frozenset[str] = field(default_factory=frozenset)
    minimum_quality: float = 0.0

    def __post_init__(self) -> None:
        if not self.sensor_id.strip() or not self.canonical_frame_id.strip():
            raise ValueError("sensor_id and canonical_frame_id must not be empty")
        channels = dict(self.channels)
        if not channels or any(not name.strip() for name in channels):
            raise ValueError("at least one named channel is required")
        required = frozenset(self.required_channels)
        if not required.issubset(channels):
            raise ValueError("required_channels must be declared in channels")
        if not math.isfinite(self.minimum_quality) or not 0 <= self.minimum_quality <= 1:
            raise ValueError("minimum_quality must be between zero and one")
        object.__setattr__(self, "channels", MappingProxyType(channels))
        object.__setattr__(self, "required_channels", required)

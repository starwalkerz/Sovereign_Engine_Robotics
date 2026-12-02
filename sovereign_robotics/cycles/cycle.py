"""Definitions and observations for independent operational cycles.

A CycleDefinition describes an intended/nominal process. A CycleObservation
records measured process state. Keeping them separate prevents the runtime
from treating a desired phase as proof of physical achievement.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from types import MappingProxyType
from enum import StrEnum
from typing import Mapping

from sovereign_robotics.cycles.phase import PhaseAngle


class CycleStatus(StrEnum):
    UNKNOWN = "unknown"
    OBSERVED = "observed"
    STALE = "stale"
    INVALID = "invalid"


@dataclass(frozen=True, slots=True)
class CycleDefinition:
    """Immutable nominal definition of a recurring process."""

    cycle_id: str
    name: str
    nominal_frequency_hz: float
    phase_offset_rad: float = 0.0
    enabled: bool = True
    metadata: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.cycle_id.strip():
            raise ValueError("cycle_id must not be empty")
        if not self.name.strip():
            raise ValueError("name must not be empty")
        if not math.isfinite(self.nominal_frequency_hz) or self.nominal_frequency_hz <= 0:
            raise ValueError("nominal_frequency_hz must be finite and greater than zero")
        if not math.isfinite(self.phase_offset_rad):
            raise ValueError("phase_offset_rad must be finite")
        object.__setattr__(self, "phase_offset_rad", PhaseAngle(self.phase_offset_rad).radians)
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class CycleObservation:
    """Measured phase and optional frequency at a monotonic timestamp.

    ``timestamp`` must use one consistent monotonic clock domain throughout a
    coordinator instance. It is not a wall-clock Unix timestamp.
    """

    cycle_id: str
    timestamp: float
    phase_rad: float
    frequency_hz: float | None = None
    source: str = "unspecified"
    quality: float = 1.0

    def __post_init__(self) -> None:
        if not self.cycle_id.strip():
            raise ValueError("cycle_id must not be empty")
        if not math.isfinite(self.timestamp) or self.timestamp < 0:
            raise ValueError("timestamp must be finite and non-negative")
        if not math.isfinite(self.phase_rad):
            raise ValueError("phase_rad must be finite")
        object.__setattr__(self, "phase_rad", PhaseAngle(self.phase_rad).radians)
        if self.frequency_hz is not None and (
            not math.isfinite(self.frequency_hz) or self.frequency_hz <= 0
        ):
            raise ValueError("frequency_hz must be finite and greater than zero")
        if not math.isfinite(self.quality) or not 0.0 <= self.quality <= 1.0:
            raise ValueError("quality must be between zero and one")
        if not self.source.strip():
            raise ValueError("source must not be empty")

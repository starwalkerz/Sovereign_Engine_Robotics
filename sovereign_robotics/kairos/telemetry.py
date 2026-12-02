"""Validated, timestamped telemetry primitives for KAIROS.

Timestamps are seconds from one monotonic clock domain. This module does not
read clocks, communicate with hardware, or infer that a command was executed.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Mapping


@dataclass(frozen=True, slots=True)
class TelemetrySample:
    """One normalized observation from a sensor or simulated source."""

    cycle_id: str
    timestamp: float
    values: Mapping[str, float]
    source: str
    sequence: int | None = None
    phase_rad: float | None = None
    quality: float = 1.0
    units: Mapping[str, str] = field(default_factory=dict)
    frame_id: str | None = None

    def __post_init__(self) -> None:
        if not self.cycle_id.strip():
            raise ValueError("cycle_id must not be empty")
        if not self.source.strip():
            raise ValueError("source must not be empty")
        if not math.isfinite(self.timestamp) or self.timestamp < 0:
            raise ValueError("timestamp must be finite and non-negative")
        if self.sequence is not None and self.sequence < 0:
            raise ValueError("sequence must be non-negative")
        if not math.isfinite(self.quality) or not 0.0 <= self.quality <= 1.0:
            raise ValueError("quality must be between zero and one")
        if self.phase_rad is not None and not math.isfinite(self.phase_rad):
            raise ValueError("phase_rad must be finite")
        normalized: dict[str, float] = {}
        for name, value in self.values.items():
            if not isinstance(name, str) or not name.strip():
                raise ValueError("telemetry channel names must be non-empty strings")
            numeric = float(value)
            if not math.isfinite(numeric):
                raise ValueError(f"telemetry value for {name!r} must be finite")
            normalized[name] = numeric
        units = dict(self.units)
        if units and set(units) != set(normalized):
            raise ValueError("telemetry units must describe every value channel")
        if any(not isinstance(unit, str) or not unit.strip() for unit in units.values()):
            raise ValueError("telemetry units must be non-empty strings")
        if self.frame_id is not None and not self.frame_id.strip():
            raise ValueError("frame_id must be non-empty when supplied")
        object.__setattr__(self, "values", MappingProxyType(normalized))
        object.__setattr__(self, "units", MappingProxyType(units))


class TelemetryBuffer:
    """Bounded per-cycle history with monotonic ordering checks."""

    def __init__(self, *, capacity_per_cycle: int = 2048) -> None:
        if capacity_per_cycle < 1:
            raise ValueError("capacity_per_cycle must be at least one")
        self.capacity_per_cycle = capacity_per_cycle
        self._samples: dict[str, deque[TelemetrySample]] = {}

    def append(self, sample: TelemetrySample) -> None:
        history = self._samples.setdefault(
            sample.cycle_id, deque(maxlen=self.capacity_per_cycle)
        )
        if history:
            previous = history[-1]
            if sample.timestamp < previous.timestamp:
                raise ValueError("telemetry timestamps must be non-decreasing")
            if (
                sample.sequence is not None
                and previous.sequence is not None
                and sample.sequence <= previous.sequence
            ):
                raise ValueError("telemetry sequence must increase")
        history.append(sample)

    def latest(self, cycle_id: str) -> TelemetrySample | None:
        history = self._samples.get(cycle_id)
        return history[-1] if history else None

    def history(self, cycle_id: str) -> tuple[TelemetrySample, ...]:
        return tuple(self._samples.get(cycle_id, ()))

    def clear(self, cycle_id: str | None = None) -> None:
        if cycle_id is None:
            self._samples.clear()
        else:
            self._samples.pop(cycle_id, None)

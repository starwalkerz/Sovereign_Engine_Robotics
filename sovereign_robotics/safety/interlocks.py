"""Fail-closed safety interlock state."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SafetyInterlockState:
    timestamp: float
    enabled: bool
    emergency_stop_asserted: bool
    guards_closed: bool
    hardware_healthy: bool

    def __post_init__(self) -> None:
        if not math.isfinite(self.timestamp) or self.timestamp < 0:
            raise ValueError("interlock timestamp must be finite and non-negative")

    @property
    def permits_motion(self) -> bool:
        return (
            self.enabled
            and not self.emergency_stop_asserted
            and self.guards_closed
            and self.hardware_healthy
        )

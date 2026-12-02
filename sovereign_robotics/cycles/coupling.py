"""Declarative phase-coupling relationships between cycles."""

from __future__ import annotations

import math
from dataclasses import dataclass

from sovereign_robotics.cycles.phase import signed_phase_error


@dataclass(frozen=True, slots=True)
class CycleCoupling:
    """A desired relative phase relationship between two cycles.

    ``strength`` is a dimensionless coupling coefficient in [0, 1]. The
    computed term is an analysis/control-design signal only; it is not an
    actuator command and must not be sent directly to hardware.
    """

    source_cycle_id: str
    target_cycle_id: str
    strength: float = 1.0
    target_phase_offset_rad: float = 0.0
    enabled: bool = True

    def __post_init__(self) -> None:
        if not self.source_cycle_id.strip() or not self.target_cycle_id.strip():
            raise ValueError("cycle identifiers must not be empty")
        if self.source_cycle_id == self.target_cycle_id:
            raise ValueError("a cycle cannot be coupled to itself")
        if not math.isfinite(self.strength) or not 0.0 <= self.strength <= 1.0:
            raise ValueError("strength must be between zero and one")
        if not math.isfinite(self.target_phase_offset_rad):
            raise ValueError("target_phase_offset_rad must be finite")

    def phase_error(self, source_phase_rad: float, target_phase_rad: float) -> float:
        """Return target phase error relative to the configured offset."""
        if not math.isfinite(source_phase_rad) or not math.isfinite(target_phase_rad):
            raise ValueError("phases must be finite")
        desired_target = source_phase_rad + self.target_phase_offset_rad
        return signed_phase_error(target_phase_rad, desired_target)

    def coupling_term(self, source_phase_rad: float, target_phase_rad: float) -> float:
        """Return a bounded Kuramoto-style phase-coupling term."""
        if not self.enabled:
            return 0.0
        return self.strength * math.sin(
            self.phase_error(source_phase_rad, target_phase_rad)
        )

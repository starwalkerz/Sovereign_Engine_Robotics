"""Circular phase arithmetic.

Angles are represented in radians and normalized to [0, 2*pi).  These helpers
are pure functions so phase calculations are deterministic and easy to test.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

TAU = 2.0 * math.pi


def _finite(value: float, name: str) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")


def wrap_radians(angle: float) -> float:
    """Normalize an angle to the half-open interval [0, 2*pi)."""
    _finite(angle, "angle")
    wrapped = angle % TAU
    # Avoid returning 2*pi due to floating-point rounding.
    return 0.0 if math.isclose(wrapped, TAU, abs_tol=1e-15) else wrapped


@dataclass(frozen=True, slots=True)
class PhaseAngle:
    """An immutable normalized phase angle."""

    radians: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "radians", wrap_radians(self.radians))

    @classmethod
    def from_cycles(cls, cycles: float) -> PhaseAngle:
        """Construct a phase from a number of completed cycles."""
        _finite(cycles, "cycles")
        return cls(cycles * TAU)

    def advance(self, radians: float) -> PhaseAngle:
        """Return a new phase advanced by ``radians``."""
        _finite(radians, "radians")
        return PhaseAngle(self.radians + radians)


def signed_phase_error(actual: float, target: float) -> float:
    """Return the shortest signed rotation from ``actual`` to ``target``.

    The result is in [-pi, pi]. At the antipodal point, the result is +pi.
    """
    _finite(actual, "actual")
    _finite(target, "target")
    delta = (target - actual + math.pi) % TAU - math.pi
    if math.isclose(delta, -math.pi, abs_tol=1e-15):
        return math.pi
    return delta


def circular_distance(first: float, second: float) -> float:
    """Return the unsigned shortest angular distance between two phases."""
    return abs(signed_phase_error(first, second))

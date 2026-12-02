"""Mechanical phase estimation from encoder observations."""

from __future__ import annotations

import math
from dataclasses import dataclass

from sovereign_robotics.cycles.cycle import CycleObservation
from sovereign_robotics.cycles.phase import PhaseAngle, TAU, signed_phase_error


@dataclass(frozen=True, slots=True)
class PhaseEstimate:
    cycle_id: str
    timestamp: float
    phase_rad: float
    frequency_hz: float | None
    quality: float
    source: str

    def __post_init__(self) -> None:
        if not self.cycle_id.strip() or not self.source.strip():
            raise ValueError("cycle_id and source must not be empty")
        if not math.isfinite(self.timestamp) or self.timestamp < 0:
            raise ValueError("timestamp must be finite and non-negative")
        object.__setattr__(self, "phase_rad", PhaseAngle(self.phase_rad).radians)
        if self.frequency_hz is not None and (
            not math.isfinite(self.frequency_hz) or self.frequency_hz <= 0
        ):
            raise ValueError("frequency_hz must be finite and positive")
        if not math.isfinite(self.quality) or not 0 <= self.quality <= 1:
            raise ValueError("quality must be between zero and one")

    def to_cycle_observation(self) -> CycleObservation:
        """Adapt this estimate to the shared cycle-coordinator contract."""
        return CycleObservation(
            cycle_id=self.cycle_id,
            timestamp=self.timestamp,
            phase_rad=self.phase_rad,
            frequency_hz=self.frequency_hz,
            source=self.source,
            quality=self.quality,
        )


class EncoderPhaseEstimator:
    """Estimate phase for rotary or approximately harmonic encoder motion.

    Rotary mode maps encoder position directly to angle. Oscillation mode uses
    x = centre + amplitude*cos(phase) and v = -amplitude*omega*sin(phase).
    It therefore requires both position and velocity; position alone cannot
    distinguish the two directions through most of an oscillation.

    Frequency is estimated from successive phase observations. Samples must
    be sufficiently frequent to avoid phase aliasing; ``max_frequency_hz``
    supplies an explicit upper bound for that assumption.
    """

    def __init__(
        self,
        cycle_id: str,
        *,
        max_frequency_hz: float,
        source: str = "encoder",
        minimum_dt_s: float = 1e-6,
    ) -> None:
        if not cycle_id.strip() or not source.strip():
            raise ValueError("cycle_id and source must not be empty")
        if not math.isfinite(max_frequency_hz) or max_frequency_hz <= 0:
            raise ValueError("max_frequency_hz must be finite and positive")
        if not math.isfinite(minimum_dt_s) or minimum_dt_s <= 0:
            raise ValueError("minimum_dt_s must be finite and positive")
        self.cycle_id = cycle_id
        self.max_frequency_hz = max_frequency_hz
        self.source = source
        self.minimum_dt_s = minimum_dt_s
        self._previous: PhaseEstimate | None = None

    def observe_rotary(
        self,
        *,
        timestamp: float,
        encoder_position_rad: float,
        quality: float = 1.0,
    ) -> PhaseEstimate:
        """Estimate phase directly from a rotary encoder angle in radians."""
        if not math.isfinite(encoder_position_rad):
            raise ValueError("encoder_position_rad must be finite")
        return self._make_estimate(
            timestamp=timestamp,
            phase=encoder_position_rad,
            quality=quality,
        )

    def observe_oscillation(
        self,
        *,
        timestamp: float,
        position: float,
        velocity: float,
        centre: float,
        amplitude: float,
        nominal_frequency_hz: float,
        quality: float = 1.0,
    ) -> PhaseEstimate:
        """Estimate harmonic phase from position and velocity measurements."""
        inputs = (position, velocity, centre, amplitude, nominal_frequency_hz)
        if not all(math.isfinite(value) for value in inputs):
            raise ValueError("oscillation inputs must be finite")
        if amplitude <= 0 or nominal_frequency_hz <= 0:
            raise ValueError("amplitude and nominal_frequency_hz must be positive")
        if nominal_frequency_hz > self.max_frequency_hz:
            raise ValueError("nominal frequency exceeds configured maximum")
        omega = TAU * nominal_frequency_hz
        normalized_position = (position - centre) / amplitude
        normalized_velocity = -velocity / (amplitude * omega)
        # atan2 remains well-defined when the joint crosses its centre point.
        phase = math.atan2(normalized_velocity, normalized_position)
        magnitude = math.hypot(normalized_position, normalized_velocity)
        model_quality = quality * max(0.0, 1.0 - abs(magnitude - 1.0))
        return self._make_estimate(
            timestamp=timestamp,
            phase=phase,
            quality=min(1.0, model_quality),
        )

    def reset(self) -> None:
        self._previous = None

    def _make_estimate(
        self, *, timestamp: float, phase: float, quality: float
    ) -> PhaseEstimate:
        if not math.isfinite(timestamp) or timestamp < 0:
            raise ValueError("timestamp must be finite and non-negative")
        if not math.isfinite(quality) or not 0 <= quality <= 1:
            raise ValueError("quality must be between zero and one")
        normalized = PhaseAngle(phase).radians
        frequency: float | None = None
        previous = self._previous
        if previous is not None:
            dt = timestamp - previous.timestamp
            if dt < self.minimum_dt_s:
                raise ValueError("encoder timestamps must advance by minimum_dt_s")
            if dt > 0.5 / self.max_frequency_hz:
                raise ValueError("sampling interval violates the configured Nyquist bound")
            delta = signed_phase_error(previous.phase_rad, normalized)
            if abs(delta) > TAU * self.max_frequency_hz * dt + 1e-9:
                raise ValueError("phase advance exceeds configured frequency bound")
            if abs(delta) > 1e-12:
                frequency = abs(delta) / (TAU * dt)
                if frequency > self.max_frequency_hz + 1e-9:
                    raise ValueError("estimated frequency exceeds configured maximum")
        estimate = PhaseEstimate(
            cycle_id=self.cycle_id,
            timestamp=timestamp,
            phase_rad=normalized,
            frequency_hz=frequency,
            quality=quality,
            source=self.source,
        )
        self._previous = estimate
        return estimate

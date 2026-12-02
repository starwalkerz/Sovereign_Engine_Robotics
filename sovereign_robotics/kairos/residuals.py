"""Phase-conditioned telemetry baselines and residual calculations."""

from __future__ import annotations

import math
from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping

from sovereign_robotics.cycles.phase import TAU
from sovereign_robotics.kairos.telemetry import TelemetrySample


@dataclass(frozen=True, slots=True)
class ChannelProfile:
    """Expected channel values and standard deviations at evenly spaced phases."""

    means: tuple[float, ...]
    standard_deviations: tuple[float, ...]

    def __post_init__(self) -> None:
        means = tuple(float(value) for value in self.means)
        deviations = tuple(float(value) for value in self.standard_deviations)
        if len(means) < 2 or len(means) != len(deviations):
            raise ValueError("profile arrays must have equal lengths of at least two")
        if not all(math.isfinite(value) for value in means):
            raise ValueError("profile means must be finite")
        if not all(math.isfinite(value) and value >= 0 for value in deviations):
            raise ValueError("standard deviations must be finite and non-negative")
        object.__setattr__(self, "means", means)
        object.__setattr__(self, "standard_deviations", deviations)


@dataclass(frozen=True, slots=True)
class PhaseConditionedProfile:
    cycle_id: str
    channels: Mapping[str, ChannelProfile]
    minimum_quality: float = 0.5

    def __post_init__(self) -> None:
        if not self.cycle_id.strip() or not self.channels:
            raise ValueError("cycle_id and at least one channel profile are required")
        if any(not isinstance(name, str) or not name.strip() for name in self.channels):
            raise ValueError("profile channel names must be non-empty strings")
        if not math.isfinite(self.minimum_quality) or not 0 <= self.minimum_quality <= 1:
            raise ValueError("minimum_quality must be between zero and one")
        lengths = {len(profile.means) for profile in self.channels.values()}
        if len(lengths) != 1:
            raise ValueError("all channel profiles must use the same phase-bin count")
        object.__setattr__(self, "channels", MappingProxyType(dict(self.channels)))

    @property
    def phase_bins(self) -> int:
        return len(next(iter(self.channels.values())).means)


@dataclass(frozen=True, slots=True)
class ChannelResidual:
    channel: str
    observed: float
    expected: float
    residual: float
    standard_deviation: float
    z_score: float | None


@dataclass(frozen=True, slots=True)
class ResidualReport:
    cycle_id: str
    timestamp: float
    phase_rad: float
    channels: Mapping[str, ChannelResidual]
    missing_channels: tuple[str, ...]
    unexpected_channels: tuple[str, ...]


class ResidualCalculator:
    """Compare a sample with a linearly interpolated phase-conditioned profile."""

    def __init__(self, profile: PhaseConditionedProfile) -> None:
        self.profile = profile

    def evaluate(self, sample: TelemetrySample) -> ResidualReport:
        if sample.cycle_id != self.profile.cycle_id:
            raise ValueError("sample cycle_id does not match profile")
        if sample.phase_rad is None:
            raise ValueError("sample must contain an estimated mechanical phase")
        if sample.quality < self.profile.minimum_quality:
            raise ValueError("sample quality is below profile minimum")
        phase_position = (sample.phase_rad % TAU) / TAU * self.profile.phase_bins
        lower = int(math.floor(phase_position)) % self.profile.phase_bins
        upper = (lower + 1) % self.profile.phase_bins
        fraction = phase_position - math.floor(phase_position)
        residuals: dict[str, ChannelResidual] = {}
        missing: list[str] = []
        for name, profile in self.profile.channels.items():
            if name not in sample.values:
                missing.append(name)
                continue
            expected = _interpolate(profile.means[lower], profile.means[upper], fraction)
            stddev = _interpolate(
                profile.standard_deviations[lower],
                profile.standard_deviations[upper],
                fraction,
            )
            observed = sample.values[name]
            residual = observed - expected
            z_score = residual / stddev if stddev > 1e-12 else None
            residuals[name] = ChannelResidual(
                channel=name,
                observed=observed,
                expected=expected,
                residual=residual,
                standard_deviation=stddev,
                z_score=z_score,
            )
        unexpected = tuple(sorted(set(sample.values) - set(self.profile.channels)))
        return ResidualReport(
            cycle_id=sample.cycle_id,
            timestamp=sample.timestamp,
            phase_rad=sample.phase_rad,
            channels=MappingProxyType(residuals),
            missing_channels=tuple(sorted(missing)),
            unexpected_channels=unexpected,
        )


def _interpolate(first: float, second: float, fraction: float) -> float:
    return first + (second - first) * fraction

"""Deterministic sensor unit and coordinate-frame normalization."""

from __future__ import annotations

import math
from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping

from sovereign_robotics.sensors.interfaces import SensorConfig, SensorPacket
from sovereign_robotics.kairos.telemetry import TelemetrySample


# Conversion is represented as canonical = value * scale + offset.
_UNIT_CONVERSIONS: dict[tuple[str, str], tuple[float, float]] = {
    ("rad", "rad"): (1.0, 0.0),
    ("deg", "rad"): (math.pi / 180.0, 0.0),
    ("m", "m"): (1.0, 0.0),
    ("cm", "m"): (0.01, 0.0),
    ("mm", "m"): (0.001, 0.0),
    ("m/s", "m/s"): (1.0, 0.0),
    ("mm/s", "m/s"): (0.001, 0.0),
    ("rad/s", "rad/s"): (1.0, 0.0),
    ("deg/s", "rad/s"): (math.pi / 180.0, 0.0),
    ("N", "N"): (1.0, 0.0),
    ("Nm", "Nm"): (1.0, 0.0),
    ("A", "A"): (1.0, 0.0),
    ("mA", "A"): (0.001, 0.0),
    ("V", "V"): (1.0, 0.0),
    ("mV", "V"): (0.001, 0.0),
    ("C", "C"): (1.0, 0.0),
    ("K", "C"): (1.0, -273.15),
    ("%", "%"): (1.0, 0.0),
}


@dataclass(frozen=True, slots=True)
class NormalizedSensorSample:
    sensor_id: str
    timestamp: float
    values: Mapping[str, float]
    units: Mapping[str, str]
    frame_id: str
    sequence: int | None
    quality: float
    missing_channels: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "values", MappingProxyType(dict(self.values)))
        object.__setattr__(self, "units", MappingProxyType(dict(self.units)))

    def to_telemetry_sample(
        self, *, cycle_id: str, phase_rad: float | None = None
    ) -> TelemetrySample:
        """Adapt canonical sensor values into KAIROS telemetry."""
        return TelemetrySample(
            cycle_id=cycle_id,
            timestamp=self.timestamp,
            values=self.values,
            source=self.sensor_id,
            sequence=self.sequence,
            phase_rad=phase_rad,
            quality=self.quality,
            units=self.units,
            frame_id=self.frame_id,
        )


class SensorNormalizer:
    """Normalize declared channels and reject undeclared frame transforms.

    This first version deliberately requires the packet's frame to equal the
    configured canonical frame. It does not pretend that relabelling a frame
    performs a geometric transform; actual transforms belong in a later,
    explicitly calibrated frame-transform subsystem.
    """

    def __init__(self, config: SensorConfig) -> None:
        self.config = config

    def normalize(self, packet: SensorPacket) -> NormalizedSensorSample:
        if packet.sensor_id != self.config.sensor_id:
            raise ValueError("packet sensor_id does not match sensor configuration")
        if packet.frame_id != self.config.canonical_frame_id:
            raise ValueError(
                "sensor frame does not match canonical frame; an explicit calibrated transform is required"
            )
        if packet.quality < self.config.minimum_quality:
            raise ValueError("sensor packet quality is below configured minimum")
        undeclared = set(packet.values) - set(self.config.channels)
        if undeclared:
            raise ValueError(f"undeclared sensor channels: {sorted(undeclared)}")
        missing = tuple(sorted(self.config.required_channels - set(packet.values)))
        if missing:
            raise ValueError(f"required sensor channels missing: {list(missing)}")

        values: dict[str, float] = {}
        units: dict[str, str] = {}
        for channel, value in packet.values.items():
            channel_config = self.config.channels[channel]
            if packet.units[channel] != channel_config.source_unit:
                raise ValueError(
                    f"unexpected source unit for {channel!r}: {packet.units[channel]!r}"
                )
            conversion = _UNIT_CONVERSIONS.get(
                (channel_config.source_unit, channel_config.canonical_unit)
            )
            if conversion is None:
                raise ValueError(
                    f"unsupported unit conversion: {channel_config.source_unit!r} -> "
                    f"{channel_config.canonical_unit!r}"
                )
            scale, offset = conversion
            normalized = value * scale + offset
            if not math.isfinite(normalized):
                raise ValueError(f"normalized value for {channel!r} is not finite")
            values[channel] = normalized
            units[channel] = channel_config.canonical_unit

        return NormalizedSensorSample(
            sensor_id=packet.sensor_id,
            timestamp=packet.timestamp,
            values=values,
            units=units,
            frame_id=self.config.canonical_frame_id,
            sequence=packet.sequence,
            quality=packet.quality,
            missing_channels=missing,
        )

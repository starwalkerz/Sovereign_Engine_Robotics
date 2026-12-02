"""Registry for sensor adapters and their normalization contracts."""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping

from sovereign_robotics.sensors.interfaces import Sensor
from sovereign_robotics.sensors.normalization import NormalizedSensorSample, SensorNormalizer


@dataclass(frozen=True, slots=True)
class SensorRegistration:
    sensor: Sensor
    normalizer: SensorNormalizer


class SensorRegistry:
    """Resolve sensors and enforce per-sensor monotonic packet ordering."""

    def __init__(self) -> None:
        self._registrations: dict[str, SensorRegistration] = {}
        self._last_samples: dict[str, NormalizedSensorSample] = {}
        self._last_sequences: dict[str, int] = {}

    @property
    def sensor_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._registrations))

    @property
    def registrations(self) -> Mapping[str, SensorRegistration]:
        return MappingProxyType(self._registrations.copy())

    def register(self, sensor: Sensor, normalizer: SensorNormalizer) -> None:
        sensor_id = sensor.sensor_id
        if not isinstance(sensor_id, str) or not sensor_id.strip():
            raise ValueError("sensor.sensor_id must be a non-empty string")
        if sensor_id != normalizer.config.sensor_id:
            raise ValueError("sensor and normalizer IDs do not match")
        if sensor_id in self._registrations:
            raise ValueError(f"sensor already registered: {sensor_id}")
        self._registrations[sensor_id] = SensorRegistration(sensor, normalizer)

    def unregister(self, sensor_id: str) -> None:
        if sensor_id not in self._registrations:
            raise KeyError(sensor_id)
        del self._registrations[sensor_id]
        self._last_samples.pop(sensor_id, None)
        self._last_sequences.pop(sensor_id, None)

    def read(self, sensor_id: str) -> NormalizedSensorSample:
        try:
            registration = self._registrations[sensor_id]
        except KeyError as exc:
            raise KeyError(f"unknown sensor: {sensor_id}") from exc
        packet = registration.sensor.read()
        sample = registration.normalizer.normalize(packet)
        previous = self._last_samples.get(sensor_id)
        if previous is not None:
            if sample.timestamp < previous.timestamp:
                raise ValueError("sensor timestamps must be non-decreasing")
        last_sequence = self._last_sequences.get(sensor_id)
        if sample.sequence is not None:
            if last_sequence is not None and sample.sequence <= last_sequence:
                raise ValueError("sensor sequence must increase")
            self._last_sequences[sensor_id] = sample.sequence
        self._last_samples[sensor_id] = sample
        return sample

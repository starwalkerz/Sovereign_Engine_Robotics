from __future__ import annotations

import math

import pytest

from sovereign_robotics.sensors import (
    SensorChannelConfig,
    SensorConfig,
    SensorNormalizer,
    SensorPacket,
    SensorRegistry,
)


class FakeSensor:
    sensor_id = "joint-encoder"

    def __init__(self, packets: list[SensorPacket]) -> None:
        self.packets = iter(packets)

    def read(self) -> SensorPacket:
        return next(self.packets)


def config() -> SensorConfig:
    return SensorConfig(
        sensor_id="joint-encoder",
        channels={
            "position": SensorChannelConfig("deg", "rad"),
            "velocity": SensorChannelConfig("deg/s", "rad/s"),
        },
        canonical_frame_id="robot_base",
        required_channels=frozenset({"position", "velocity"}),
        minimum_quality=0.8,
    )


def packet(timestamp: float = 1.0, sequence: int = 1) -> SensorPacket:
    return SensorPacket(
        sensor_id="joint-encoder",
        timestamp=timestamp,
        values={"position": 180.0, "velocity": 90.0},
        units={"position": "deg", "velocity": "deg/s"},
        frame_id="robot_base",
        sequence=sequence,
        quality=0.95,
    )


def test_normalizer_converts_units_and_preserves_frame() -> None:
    sample = SensorNormalizer(config()).normalize(packet())
    assert sample.values["position"] == pytest.approx(math.pi)
    assert sample.values["velocity"] == pytest.approx(math.pi / 2)
    assert sample.units["position"] == "rad"
    assert sample.frame_id == "robot_base"


def test_normalized_sample_adapts_to_kairos_with_units() -> None:
    sample = SensorNormalizer(config()).normalize(packet())
    telemetry = sample.to_telemetry_sample(cycle_id="joint-1", phase_rad=0.5)
    assert telemetry.cycle_id == "joint-1"
    assert telemetry.values["position"] == pytest.approx(math.pi)
    assert telemetry.units["position"] == "rad"
    assert telemetry.frame_id == "robot_base"
    assert telemetry.phase_rad == 0.5


def test_rejects_wrong_frame_instead_of_relabeling() -> None:
    bad = SensorPacket(
        sensor_id="joint-encoder", timestamp=1.0,
        values={"position": 1.0, "velocity": 2.0},
        units={"position": "deg", "velocity": "deg/s"},
        frame_id="camera_frame", sequence=1,
    )
    with pytest.raises(ValueError, match="calibrated transform"):
        SensorNormalizer(config()).normalize(bad)


def test_rejects_wrong_unit_and_missing_required_channel() -> None:
    wrong_unit = SensorPacket(
        sensor_id="joint-encoder", timestamp=1.0,
        values={"position": 1.0, "velocity": 2.0},
        units={"position": "rad", "velocity": "deg/s"},
        frame_id="robot_base",
    )
    with pytest.raises(ValueError, match="unexpected source unit"):
        SensorNormalizer(config()).normalize(wrong_unit)
    missing = SensorPacket(
        sensor_id="joint-encoder", timestamp=1.0,
        values={"position": 1.0}, units={"position": "deg"},
        frame_id="robot_base",
    )
    with pytest.raises(ValueError, match="required sensor channels"):
        SensorNormalizer(config()).normalize(missing)


def test_rejects_low_quality_and_undeclared_channels() -> None:
    low_quality = SensorPacket(
        sensor_id="joint-encoder", timestamp=1.0,
        values={"position": 1.0, "velocity": 2.0},
        units={"position": "deg", "velocity": "deg/s"},
        frame_id="robot_base", quality=0.2,
    )
    with pytest.raises(ValueError, match="quality"):
        SensorNormalizer(config()).normalize(low_quality)
    extra = SensorPacket(
        sensor_id="joint-encoder", timestamp=1.0,
        values={"position": 1.0, "velocity": 2.0, "temperature": 20.0},
        units={"position": "deg", "velocity": "deg/s", "temperature": "C"},
        frame_id="robot_base",
    )
    with pytest.raises(ValueError, match="undeclared"):
        SensorNormalizer(config()).normalize(extra)


def test_registry_enforces_identity_and_monotonic_order() -> None:
    registry = SensorRegistry()
    registry.register(FakeSensor([packet(1.0, 1), packet(0.9, 2)]), SensorNormalizer(config()))
    assert registry.read("joint-encoder").sequence == 1
    with pytest.raises(ValueError, match="non-decreasing"):
        registry.read("joint-encoder")


def test_registry_rejects_duplicate_and_unknown_sensor() -> None:
    registry = SensorRegistry()
    sensor = FakeSensor([packet()])
    registry.register(sensor, SensorNormalizer(config()))
    with pytest.raises(ValueError, match="already registered"):
        registry.register(sensor, SensorNormalizer(config()))
    with pytest.raises(KeyError, match="unknown sensor"):
        registry.read("missing")


def test_registry_remembers_last_sequence_across_unsequenced_packet() -> None:
    unsequenced = SensorPacket(
        sensor_id="joint-encoder", timestamp=1.5,
        values={"position": 180.0, "velocity": 90.0},
        units={"position": "deg", "velocity": "deg/s"},
        frame_id="robot_base", sequence=None, quality=0.95,
    )
    registry = SensorRegistry()
    registry.register(
        FakeSensor([packet(1.0, 10), unsequenced, packet(2.0, 9)]),
        SensorNormalizer(config()),
    )
    registry.read("joint-encoder")
    registry.read("joint-encoder")
    with pytest.raises(ValueError, match="sequence must increase"):
        registry.read("joint-encoder")

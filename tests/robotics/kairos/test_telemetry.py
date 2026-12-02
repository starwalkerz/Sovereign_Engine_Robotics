import pytest

from sovereign_robotics.kairos.telemetry import TelemetryBuffer, TelemetrySample


def sample(timestamp: float, sequence: int = 0) -> TelemetrySample:
    return TelemetrySample("joint-1", timestamp, {"current": 1.2}, "sim", sequence)


def test_sample_is_immutable_and_validated() -> None:
    values = {"current": 1.2}
    item = TelemetrySample("joint-1", 1.0, values, "sim")
    values["current"] = 9.0
    assert item.values["current"] == 1.2
    with pytest.raises(TypeError):
        item.values["current"] = 2.0  # type: ignore[index]
    with pytest.raises(ValueError):
        TelemetrySample("joint-1", 1.0, {"current": float("nan")}, "sim")


def test_buffer_orders_and_bounds_history() -> None:
    buffer = TelemetryBuffer(capacity_per_cycle=2)
    buffer.append(sample(1.0, 1))
    buffer.append(sample(2.0, 2))
    buffer.append(sample(3.0, 3))
    assert [item.timestamp for item in buffer.history("joint-1")] == [2.0, 3.0]
    with pytest.raises(ValueError):
        buffer.append(sample(2.5, 4))
    with pytest.raises(ValueError):
        buffer.append(sample(3.0, 3))


def test_buffer_clear_one_or_all_cycles() -> None:
    buffer = TelemetryBuffer()
    buffer.append(sample(1.0, 1))
    buffer.clear("joint-1")
    assert buffer.latest("joint-1") is None

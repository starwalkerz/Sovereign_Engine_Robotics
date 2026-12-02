import math

import pytest

from sovereign_robotics.kairos.phase_estimation import EncoderPhaseEstimator


def test_rotary_phase_comes_from_encoder_not_elapsed_clock() -> None:
    estimator = EncoderPhaseEstimator("wheel", max_frequency_hz=5.0)
    first = estimator.observe_rotary(timestamp=10.0, encoder_position_rad=0.0)
    second = estimator.observe_rotary(timestamp=10.05, encoder_position_rad=math.pi / 2)
    assert first.frequency_hz is None
    assert second.phase_rad == pytest.approx(math.pi / 2)
    assert second.frequency_hz == pytest.approx(5.0)


def test_rotary_phase_wraps_at_revolution() -> None:
    estimator = EncoderPhaseEstimator("wheel", max_frequency_hz=2.0)
    estimator.observe_rotary(timestamp=0.0, encoder_position_rad=2 * math.pi - 0.1)
    estimate = estimator.observe_rotary(timestamp=0.02, encoder_position_rad=0.1)
    assert estimate.phase_rad == pytest.approx(0.1)
    assert estimate.frequency_hz == pytest.approx(0.2 / (2 * math.pi * 0.02))


def test_oscillation_uses_position_and_velocity_to_resolve_direction() -> None:
    estimator = EncoderPhaseEstimator("elbow", max_frequency_hz=3.0)
    estimate = estimator.observe_oscillation(
        timestamp=1.0,
        position=0.0,
        velocity=-2 * math.pi,
        centre=0.0,
        amplitude=1.0,
        nominal_frequency_hz=1.0,
    )
    assert estimate.phase_rad == pytest.approx(math.pi / 2)
    assert estimate.quality == pytest.approx(1.0)


def test_estimator_rejects_timestamp_regression_and_frequency_aliasing() -> None:
    estimator = EncoderPhaseEstimator("wheel", max_frequency_hz=4.0)
    estimator.observe_rotary(timestamp=1.0, encoder_position_rad=0.0)
    with pytest.raises(ValueError, match="timestamps"):
        estimator.observe_rotary(timestamp=0.9, encoder_position_rad=0.1)


def test_estimator_rejects_nonfinite_and_out_of_bound_values() -> None:
    estimator = EncoderPhaseEstimator("wheel", max_frequency_hz=1.0)
    with pytest.raises(ValueError):
        estimator.observe_rotary(timestamp=0.0, encoder_position_rad=float("nan"))
    estimator.observe_rotary(timestamp=0.0, encoder_position_rad=0.0)
    with pytest.raises(ValueError, match="frequency bound"):
        estimator.observe_rotary(timestamp=0.1, encoder_position_rad=math.pi)


def test_estimate_converts_to_shared_cycle_observation() -> None:
    estimator = EncoderPhaseEstimator("wheel", max_frequency_hz=2.0)
    estimate = estimator.observe_rotary(timestamp=1.0, encoder_position_rad=0.5)
    observation = estimate.to_cycle_observation()
    assert observation.cycle_id == "wheel"
    assert observation.phase_rad == pytest.approx(0.5)
    assert observation.source == "encoder"


def test_estimator_enforces_nyquist_sampling_interval() -> None:
    estimator = EncoderPhaseEstimator("wheel", max_frequency_hz=5.0)
    estimator.observe_rotary(timestamp=0.0, encoder_position_rad=0.0)
    with pytest.raises(ValueError, match="Nyquist"):
        estimator.observe_rotary(timestamp=0.11, encoder_position_rad=0.1)

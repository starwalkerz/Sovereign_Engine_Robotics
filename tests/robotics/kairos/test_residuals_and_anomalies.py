import math

import pytest

from sovereign_robotics.kairos import (
    AnomalyDetector,
    AnomalySeverity,
    ChannelProfile,
    PhaseConditionedProfile,
    ResidualCalculator,
    TelemetrySample,
)


def profile() -> PhaseConditionedProfile:
    return PhaseConditionedProfile(
        "joint-1",
        {
            "motor_current": ChannelProfile(
                means=(1.0, 2.0, 3.0, 2.0),
                standard_deviations=(0.1, 0.1, 0.1, 0.1),
            ),
            "torque": ChannelProfile(
                means=(4.0, 4.0, 4.0, 4.0),
                standard_deviations=(0.2, 0.2, 0.2, 0.2),
            ),
        },
    )


def test_residuals_are_conditioned_on_mechanical_phase() -> None:
    calculator = ResidualCalculator(profile())
    sample = TelemetrySample(
        "joint-1", 2.0, {"motor_current": 2.5, "torque": 4.0}, "encoder",
        phase_rad=math.pi,
    )
    report = calculator.evaluate(sample)
    assert report.channels["motor_current"].expected == pytest.approx(3.0)
    assert report.channels["motor_current"].residual == pytest.approx(-0.5)
    assert report.channels["motor_current"].z_score == pytest.approx(-5.0)


def test_residual_report_marks_missing_and_unexpected_channels() -> None:
    report = ResidualCalculator(profile()).evaluate(
        TelemetrySample("joint-1", 2.0, {"motor_current": 2.0, "temperature": 30}, "sim", phase_rad=0.0)
    )
    assert report.missing_channels == ("torque",)
    assert report.unexpected_channels == ("temperature",)


def test_residual_calculator_rejects_wrong_cycle_missing_phase_and_low_quality() -> None:
    calculator = ResidualCalculator(profile())
    with pytest.raises(ValueError, match="cycle_id"):
        calculator.evaluate(TelemetrySample("other", 1, {"motor_current": 1}, "sim", phase_rad=0))
    with pytest.raises(ValueError, match="phase"):
        calculator.evaluate(TelemetrySample("joint-1", 1, {"motor_current": 1}, "sim"))
    with pytest.raises(ValueError, match="quality"):
        calculator.evaluate(TelemetrySample("joint-1", 1, {"motor_current": 1}, "sim", phase_rad=0, quality=0.1))


def test_detector_classifies_warning_and_critical_deviations() -> None:
    calculator = ResidualCalculator(profile())
    detector = AnomalyDetector(warning_z=3.0, critical_z=5.0)
    warning = calculator.evaluate(
        TelemetrySample("joint-1", 1, {"motor_current": 2.7, "torque": 4}, "sim", phase_rad=math.pi)
    )
    critical = calculator.evaluate(
        TelemetrySample("joint-1", 2, {"motor_current": 2.4, "torque": 4}, "sim", phase_rad=math.pi)
    )
    assert detector.evaluate(warning).severity is AnomalySeverity.WARNING
    assert detector.evaluate(critical).severity is AnomalySeverity.CRITICAL


def test_detector_requires_complete_data_by_default() -> None:
    report = ResidualCalculator(profile()).evaluate(
        TelemetrySample("joint-1", 1, {"motor_current": 2}, "sim", phase_rad=math.pi)
    )
    result = AnomalyDetector().evaluate(report)
    assert result.severity is AnomalySeverity.INSUFFICIENT_DATA


def test_absolute_limit_works_when_variance_is_zero() -> None:
    exact_profile = PhaseConditionedProfile(
        "joint-1", {"temperature": ChannelProfile((20.0, 20.0), (0.0, 0.0))}
    )
    residual = ResidualCalculator(exact_profile).evaluate(
        TelemetrySample("joint-1", 1, {"temperature": 23.0}, "sim", phase_rad=0.0)
    )
    result = AnomalyDetector(absolute_limits={"temperature": 2.0}).evaluate(residual)
    assert result.severity is AnomalySeverity.CRITICAL


def test_profile_rejects_inconsistent_phase_bins() -> None:
    with pytest.raises(ValueError, match="same phase-bin"):
        PhaseConditionedProfile(
            "joint-1",
            {
                "a": ChannelProfile((1, 2), (0.1, 0.1)),
                "b": ChannelProfile((1, 2, 3), (0.1, 0.1, 0.1)),
            },
        )

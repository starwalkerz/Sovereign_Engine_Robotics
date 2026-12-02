import math

import pytest

from sovereign_robotics.cycles.phase import (
    PhaseAngle,
    circular_distance,
    signed_phase_error,
    wrap_radians,
)


def test_wraps_positive_and_negative_angles() -> None:
    assert wrap_radians(2 * math.pi) == 0.0
    assert wrap_radians(-math.pi / 2) == pytest.approx(3 * math.pi / 2)


def test_phase_angle_is_normalized_and_immutable() -> None:
    phase = PhaseAngle(-math.pi / 2)
    assert phase.radians == pytest.approx(3 * math.pi / 2)
    assert phase.advance(math.pi / 2).radians == pytest.approx(0.0)


def test_signed_error_uses_shortest_direction() -> None:
    assert signed_phase_error(math.radians(350), math.radians(10)) == pytest.approx(
        math.radians(20)
    )
    assert signed_phase_error(0.0, math.pi) == pytest.approx(math.pi)
    assert circular_distance(0.0, 2 * math.pi - 0.1) == pytest.approx(0.1)


@pytest.mark.parametrize("value", [math.inf, -math.inf, math.nan])
def test_rejects_non_finite_phase(value: float) -> None:
    with pytest.raises(ValueError):
        PhaseAngle(value)

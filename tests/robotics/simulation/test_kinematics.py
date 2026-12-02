from __future__ import annotations

import math

import pytest

from sovereign_robotics.simulation.kinematics import (
    ElbowBranch,
    PlanarArmKinematics,
    PlanarJointAngles,
    UnreachableTargetError,
)


def test_forward_kinematics_for_straight_arm() -> None:
    arm = PlanarArmKinematics(1.0, 1.0)
    assert arm.forward(PlanarJointAngles(0.0, 0.0)) == pytest.approx((2.0, 0.0))


@pytest.mark.parametrize("branch", [ElbowBranch.DOWN, ElbowBranch.UP])
def test_inverse_kinematics_round_trip(branch: ElbowBranch) -> None:
    arm = PlanarArmKinematics(1.2, 0.8)
    target = (0.7, 0.9)
    joints = arm.inverse(*target, branch=branch)
    assert arm.forward(joints) == pytest.approx(target, abs=1e-10)


def test_inverse_kinematics_rejects_unreachable_target() -> None:
    arm = PlanarArmKinematics(1.0, 1.0)
    with pytest.raises(UnreachableTargetError):
        arm.inverse(3.0, 0.0)


def test_link_lengths_must_be_positive_and_finite() -> None:
    with pytest.raises(ValueError):
        PlanarArmKinematics(0.0, 1.0)
    with pytest.raises(ValueError):
        PlanarArmKinematics(1.0, math.inf)

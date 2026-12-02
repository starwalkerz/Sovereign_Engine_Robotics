from __future__ import annotations

import math

import pytest

from sovereign_robotics.actuators.interfaces import JointLimits
from sovereign_robotics.safety.interlocks import SafetyInterlockState
from sovereign_robotics.simulation.kinematics import PlanarJointAngles
from sovereign_robotics.simulation.planar_arm import SimulatedPlanarArm


def test_simulated_arm_moves_with_velocity_limited_feedback() -> None:
    arm = SimulatedPlanarArm(
        upper_link=1.0,
        forearm_link=1.0,
        shoulder_limits=JointLimits(-math.pi, math.pi, 1.0),
        elbow_limits=JointLimits(-math.pi, math.pi, 1.0),
    )
    result = arm.move_to(PlanarJointAngles(0.5, 0.25), dt=0.01)
    assert result.reached
    assert result.steps > 1
    assert result.feedback.positions["shoulder"] == pytest.approx(0.5)
    assert result.feedback.positions["elbow"] == pytest.approx(0.25)
    assert result.feedback.timestamp == pytest.approx(result.steps * 0.01)


def test_simulated_arm_rejects_joint_limit_violation() -> None:
    arm = SimulatedPlanarArm(
        shoulder_limits=JointLimits(-0.5, 0.5, 1.0),
        elbow_limits=JointLimits(-1.0, 1.0, 1.0),
    )
    with pytest.raises(ValueError, match="position limits"):
        arm.move_to(PlanarJointAngles(0.75, 0.0))


def test_simulated_arm_fails_closed_when_estop_is_asserted() -> None:
    arm = SimulatedPlanarArm()
    arm.set_interlocks(
        SafetyInterlockState(
            timestamp=0.0,
            enabled=True,
            emergency_stop_asserted=True,
            guards_closed=True,
            hardware_healthy=True,
        )
    )
    result = arm.move_to(PlanarJointAngles(0.2, 0.1))
    assert not result.reached
    assert result.decision is not None
    assert not result.decision.accepted
    assert "emergency stop is asserted" in result.decision.reasons
    assert arm.joints == PlanarJointAngles(0.0, 0.0)


def test_gripper_state_is_explicit() -> None:
    arm = SimulatedPlanarArm()
    assert not arm.gripper_closed
    arm.set_gripper(closed=True)
    assert arm.gripper_closed

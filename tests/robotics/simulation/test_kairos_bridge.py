from __future__ import annotations

import pytest

from sovereign_robotics.cycles.cycle import CycleStatus
from sovereign_robotics.simulation.kairos_bridge import PlanarArmKAIROSMonitor
from sovereign_robotics.simulation.planar_arm import SimulatedPlanarArm
from sovereign_robotics.simulation.kinematics import PlanarJointAngles


def test_kairos_monitor_observes_measured_joint_phase() -> None:
    arm = SimulatedPlanarArm()
    monitor = PlanarArmKAIROSMonitor(arm.actuator_id)

    first = monitor.observe(arm.feedback)
    assert first.statuses[f"{arm.actuator_id}:shoulder"] is CycleStatus.OBSERVED
    assert first.statuses[f"{arm.actuator_id}:elbow"] is CycleStatus.OBSERVED

    arm.command_joint_targets(PlanarJointAngles(0.02, 0.01), now=0.0, dt=0.01)
    second = monitor.observe(arm.feedback)
    shoulder = second.observations[f"{arm.actuator_id}:shoulder"]
    assert shoulder.phase_rad == pytest.approx(0.02)
    assert shoulder.frequency_hz == pytest.approx(0.02 / (2 * 3.141592653589793 * 0.01))


def test_kairos_monitor_rejects_feedback_from_another_actuator() -> None:
    arm = SimulatedPlanarArm(actuator_id="arm-a")
    monitor = PlanarArmKAIROSMonitor("arm-b")
    with pytest.raises(ValueError, match="identity"):
        monitor.observe(arm.feedback)

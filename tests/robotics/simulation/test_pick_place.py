from __future__ import annotations

import pytest

from sovereign_robotics.simulation.pick_place import (
    PickPlaceStatus,
    execute_pick_and_place,
)
from sovereign_robotics.simulation.planar_arm import SimulatedPlanarArm


def test_pick_and_place_completes_deterministically() -> None:
    arm = SimulatedPlanarArm()
    result = execute_pick_and_place(
        arm,
        pick=(1.0, 1.0),
        place=(0.0, 2.0),
        dt=0.01,
    )
    assert result.status is PickPlaceStatus.COMPLETED
    assert result.completed
    assert not result.object_held
    assert not arm.gripper_closed
    assert result.final_position == pytest.approx((0.0, 2.0), abs=1e-4)
    assert result.events[-1] == "task_completed"


def test_pick_and_place_reports_unreachable_target() -> None:
    arm = SimulatedPlanarArm()
    result = execute_pick_and_place(arm, pick=(5.0, 0.0), place=(0.0, 1.0))
    assert result.status is PickPlaceStatus.UNREACHABLE
    assert not result.completed

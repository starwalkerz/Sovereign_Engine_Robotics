"""Deterministic pick-and-place task for the simulated planar arm."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from sovereign_robotics.simulation.planar_arm import MoveResult, SimulatedPlanarArm


class PickPlaceStatus(StrEnum):
    COMPLETED = "completed"
    UNREACHABLE = "unreachable"
    MOTION_REJECTED = "motion_rejected"
    MOTION_TIMEOUT = "motion_timeout"


@dataclass(frozen=True, slots=True)
class PickPlaceResult:
    status: PickPlaceStatus
    events: tuple[str, ...]
    pick_motion: MoveResult | None
    place_motion: MoveResult | None
    object_held: bool
    final_position: tuple[float, float]

    @property
    def completed(self) -> bool:
        return self.status is PickPlaceStatus.COMPLETED


def execute_pick_and_place(
    arm: SimulatedPlanarArm,
    pick: tuple[float, float],
    place: tuple[float, float],
    *,
    dt: float = 0.01,
    tolerance: float = 1e-4,
    max_steps_per_motion: int = 10_000,
) -> PickPlaceResult:
    """Pick a point-object at ``pick`` and carry it to ``place``.

    The simulator models grasping as a binary gripper state. It does not model
    object geometry, contact forces, collisions, gravity or slip.
    """
    events = ["task_started", "approaching_pick"]
    pick_motion: MoveResult | None = None
    place_motion: MoveResult | None = None

    try:
        pick_motion = arm.move_to_xy(
            *pick, dt=dt, tolerance=tolerance, max_steps=max_steps_per_motion
        )
        if not pick_motion.reached:
            status = (
                PickPlaceStatus.MOTION_REJECTED
                if pick_motion.decision is not None and not pick_motion.decision.accepted
                else PickPlaceStatus.MOTION_TIMEOUT
            )
            events.append("pick_motion_failed")
            return PickPlaceResult(
                status, tuple(events), pick_motion, None, False, arm.end_effector
            )
        events.extend(("at_pick_position", "gripper_closed", "object_grasped"))
        arm.set_gripper(closed=True)

        events.append("moving_to_place")
        place_motion = arm.move_to_xy(
            *place, dt=dt, tolerance=tolerance, max_steps=max_steps_per_motion
        )
        if not place_motion.reached:
            status = (
                PickPlaceStatus.MOTION_REJECTED
                if place_motion.decision is not None and not place_motion.decision.accepted
                else PickPlaceStatus.MOTION_TIMEOUT
            )
            events.append("place_motion_failed")
            return PickPlaceResult(
                status, tuple(events), pick_motion, place_motion, True, arm.end_effector
            )

        events.extend(("at_place_position", "gripper_opened", "object_released", "task_completed"))
        arm.set_gripper(closed=False)
        return PickPlaceResult(
            PickPlaceStatus.COMPLETED,
            tuple(events),
            pick_motion,
            place_motion,
            False,
            arm.end_effector,
        )
    except (ValueError, ArithmeticError):
        events.append("target_unreachable_or_invalid")
        return PickPlaceResult(
            PickPlaceStatus.UNREACHABLE,
            tuple(events),
            pick_motion,
            place_motion,
            arm.gripper_closed,
            arm.end_effector,
        )

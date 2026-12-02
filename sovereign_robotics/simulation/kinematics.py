"""Pure forward and inverse kinematics for a two-link planar arm."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum


class UnreachableTargetError(ValueError):
    """Raised when a Cartesian target is outside the arm's workspace."""


class ElbowBranch(StrEnum):
    DOWN = "down"
    UP = "up"


@dataclass(frozen=True, slots=True)
class PlanarJointAngles:
    shoulder: float
    elbow: float

    def __post_init__(self) -> None:
        if not math.isfinite(self.shoulder) or not math.isfinite(self.elbow):
            raise ValueError("joint angles must be finite")


class PlanarArmKinematics:
    """Kinematics for two revolute joints in a single plane.

    Angles are radians. The shoulder angle is measured from the positive
    horizontal axis; the elbow angle is relative to the upper link.
    """

    def __init__(self, upper_link: float, forearm_link: float) -> None:
        if (
            not math.isfinite(upper_link)
            or not math.isfinite(forearm_link)
            or upper_link <= 0
            or forearm_link <= 0
        ):
            raise ValueError("link lengths must be finite and positive")
        self.upper_link = float(upper_link)
        self.forearm_link = float(forearm_link)

    def forward(self, joints: PlanarJointAngles) -> tuple[float, float]:
        shoulder = joints.shoulder
        combined = shoulder + joints.elbow
        x = self.upper_link * math.cos(shoulder) + self.forearm_link * math.cos(combined)
        y = self.upper_link * math.sin(shoulder) + self.forearm_link * math.sin(combined)
        return (x, y)

    def inverse(
        self,
        x: float,
        y: float,
        *,
        branch: ElbowBranch = ElbowBranch.DOWN,
    ) -> PlanarJointAngles:
        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError("target coordinates must be finite")
        radius_sq = x * x + y * y
        l1, l2 = self.upper_link, self.forearm_link
        cosine = (radius_sq - l1 * l1 - l2 * l2) / (2.0 * l1 * l2)
        tolerance = 1e-12
        if cosine < -1.0 - tolerance or cosine > 1.0 + tolerance:
            raise UnreachableTargetError(
                f"target ({x:.6g}, {y:.6g}) is outside the arm workspace"
            )
        cosine = min(1.0, max(-1.0, cosine))
        elbow_magnitude = math.acos(cosine)
        elbow = elbow_magnitude if branch is ElbowBranch.DOWN else -elbow_magnitude
        shoulder = math.atan2(y, x) - math.atan2(
            l2 * math.sin(elbow), l1 + l2 * math.cos(elbow)
        )
        return PlanarJointAngles(shoulder=shoulder, elbow=elbow)

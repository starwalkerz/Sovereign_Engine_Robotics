"""Bridge measured planar-arm encoder feedback into KAIROS cycle observations."""

from __future__ import annotations

from sovereign_robotics.actuators.interfaces import ActuatorFeedback
from sovereign_robotics.cycles.coordinator import (
    CoordinationSnapshot,
    CycleCoordinator,
)
from sovereign_robotics.cycles.cycle import CycleDefinition
from sovereign_robotics.kairos.phase_estimation import EncoderPhaseEstimator


class PlanarArmKAIROSMonitor:
    """Track measured joint-angle phase without issuing motion commands."""

    def __init__(
        self,
        actuator_id: str,
        *,
        nominal_frequency_hz: float = 0.25,
        maximum_frequency_hz: float = 1.0,
        maximum_observation_age_s: float = 0.1,
    ) -> None:
        if not actuator_id.strip():
            raise ValueError("actuator_id must not be empty")
        self.actuator_id = actuator_id
        self.coordinator = CycleCoordinator(
            max_observation_age_s=maximum_observation_age_s
        )
        self._estimators: dict[str, EncoderPhaseEstimator] = {}
        for joint in ("shoulder", "elbow"):
            cycle_id = f"{actuator_id}:{joint}"
            self.coordinator.register_cycle(
                CycleDefinition(
                    cycle_id=cycle_id,
                    name=f"{joint} encoder phase",
                    nominal_frequency_hz=nominal_frequency_hz,
                    metadata={"actuator_id": actuator_id, "joint": joint},
                )
            )
            self._estimators[joint] = EncoderPhaseEstimator(
                cycle_id,
                max_frequency_hz=maximum_frequency_hz,
                source=f"{actuator_id}:{joint}:simulated-encoder",
            )

    def observe(self, feedback: ActuatorFeedback) -> CoordinationSnapshot:
        """Convert measured joint positions to KAIROS phase observations."""
        if feedback.actuator_id != self.actuator_id:
            raise ValueError("feedback actuator identity does not match monitor")
        for joint, estimator in self._estimators.items():
            if joint not in feedback.positions:
                raise ValueError(f"feedback is missing joint {joint!r}")
            estimate = estimator.observe_rotary(
                timestamp=feedback.timestamp,
                encoder_position_rad=feedback.positions[joint],
            )
            self.coordinator.observe(estimate.to_cycle_observation())
        return self.coordinator.snapshot(now=feedback.timestamp)

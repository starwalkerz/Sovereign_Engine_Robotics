"""Hardware-independent actuator contracts and registry."""

from sovereign_robotics.actuators.interfaces import (
    Actuator,
    ActuatorCapabilities,
    ActuatorCommand,
    ActuatorFeedback,
    JointLimits,
)
from sovereign_robotics.actuators.registry import ActuatorRegistry

__all__ = [
    "Actuator",
    "ActuatorCapabilities",
    "ActuatorCommand",
    "ActuatorFeedback",
    "ActuatorRegistry",
    "JointLimits",
]

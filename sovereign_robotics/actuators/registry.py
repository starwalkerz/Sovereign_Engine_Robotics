"""Registry for actuator adapters; registration never submits commands."""

from __future__ import annotations

from types import MappingProxyType
from typing import Mapping

from sovereign_robotics.actuators.interfaces import Actuator


class ActuatorRegistry:
    def __init__(self) -> None:
        self._actuators: dict[str, Actuator] = {}

    @property
    def actuator_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._actuators))

    @property
    def actuators(self) -> Mapping[str, Actuator]:
        return MappingProxyType(self._actuators.copy())

    def register(self, actuator: Actuator) -> None:
        actuator_id = actuator.actuator_id
        if not isinstance(actuator_id, str) or not actuator_id.strip():
            raise ValueError("actuator_id must be a non-empty string")
        if actuator.capabilities.actuator_id != actuator_id:
            raise ValueError("actuator capabilities ID does not match adapter")
        if actuator_id in self._actuators:
            raise ValueError(f"actuator already registered: {actuator_id}")
        self._actuators[actuator_id] = actuator

    def get(self, actuator_id: str) -> Actuator:
        try:
            return self._actuators[actuator_id]
        except KeyError as exc:
            raise KeyError(f"unknown actuator: {actuator_id}") from exc

    def unregister(self, actuator_id: str) -> None:
        if actuator_id not in self._actuators:
            raise KeyError(actuator_id)
        del self._actuators[actuator_id]

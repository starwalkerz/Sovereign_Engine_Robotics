"""Deterministic in-memory coordinator for declared operational cycles.

The coordinator stores observations and evaluates relationships. It does not
schedule real-time threads, command actuators, or guarantee hard real-time
behaviour. Hardware control belongs in a separately supervised control layer.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping

from sovereign_robotics.cycles.coupling import CycleCoupling
from sovereign_robotics.cycles.cycle import CycleDefinition, CycleObservation, CycleStatus
from sovereign_robotics.cycles.synchronization import (
    SynchronizationEvaluation,
    SynchronizationRule,
    evaluate_synchronization,
)


@dataclass(frozen=True, slots=True)
class CoordinationSnapshot:
    timestamp: float
    observations: Mapping[str, CycleObservation]
    statuses: Mapping[str, CycleStatus]
    synchronization: Mapping[str, SynchronizationEvaluation]
    coupling_terms: Mapping[str, float]


class CycleCoordinator:
    """Collect cycle observations and compute deterministic coordination state."""

    def __init__(self, *, max_observation_age_s: float = 0.1) -> None:
        if not math.isfinite(max_observation_age_s) or max_observation_age_s < 0:
            raise ValueError("max_observation_age_s must be finite and non-negative")
        self.max_observation_age_s = max_observation_age_s
        self._definitions: dict[str, CycleDefinition] = {}
        self._observations: dict[str, CycleObservation] = {}
        self._couplings: dict[str, CycleCoupling] = {}
        self._rules: dict[str, SynchronizationRule] = {}

    @property
    def definitions(self) -> Mapping[str, CycleDefinition]:
        return MappingProxyType(self._definitions.copy())

    def register_cycle(self, definition: CycleDefinition) -> None:
        if definition.cycle_id in self._definitions:
            raise ValueError(f"cycle already registered: {definition.cycle_id}")
        self._definitions[definition.cycle_id] = definition

    def register_coupling(self, coupling: CycleCoupling) -> None:
        if coupling.source_cycle_id not in self._definitions:
            raise KeyError(f"unknown source cycle: {coupling.source_cycle_id}")
        if coupling.target_cycle_id not in self._definitions:
            raise KeyError(f"unknown target cycle: {coupling.target_cycle_id}")
        key = f"{coupling.source_cycle_id}->{coupling.target_cycle_id}"
        if key in self._couplings:
            raise ValueError(f"coupling already registered: {key}")
        self._couplings[key] = coupling

    def register_synchronization_rule(self, rule: SynchronizationRule) -> None:
        if rule.first_cycle_id not in self._definitions:
            raise KeyError(f"unknown first cycle: {rule.first_cycle_id}")
        if rule.second_cycle_id not in self._definitions:
            raise KeyError(f"unknown second cycle: {rule.second_cycle_id}")
        if rule.rule_id in self._rules:
            raise ValueError(f"synchronization rule already registered: {rule.rule_id}")
        self._rules[rule.rule_id] = rule

    def observe(self, observation: CycleObservation) -> None:
        if observation.cycle_id not in self._definitions:
            raise KeyError(f"unknown cycle: {observation.cycle_id}")
        previous = self._observations.get(observation.cycle_id)
        if previous is not None and observation.timestamp < previous.timestamp:
            raise ValueError("observation timestamps must be non-decreasing per cycle")
        self._observations[observation.cycle_id] = observation

    def snapshot(self, *, now: float) -> CoordinationSnapshot:
        if not math.isfinite(now) or now < 0:
            raise ValueError("now must be finite and non-negative")
        observations = dict(self._observations)
        statuses: dict[str, CycleStatus] = {}
        for cycle_id, definition in self._definitions.items():
            observation = observations.get(cycle_id)
            if not definition.enabled or observation is None:
                statuses[cycle_id] = CycleStatus.UNKNOWN
            elif observation.timestamp > now:
                raise ValueError(f"observation for {cycle_id} is from the future")
            elif now - observation.timestamp > self.max_observation_age_s:
                statuses[cycle_id] = CycleStatus.STALE
            else:
                statuses[cycle_id] = CycleStatus.OBSERVED

        synchronization: dict[str, SynchronizationEvaluation] = {}
        for rule_id, rule in self._rules.items():
            synchronization[rule_id] = evaluate_synchronization(
                rule,
                observations.get(rule.first_cycle_id),
                observations.get(rule.second_cycle_id),
                now=now,
            )

        coupling_terms: dict[str, float] = {}
        for key, coupling in self._couplings.items():
            source = observations.get(coupling.source_cycle_id)
            target = observations.get(coupling.target_cycle_id)
            if (
                not coupling.enabled
                or source is None
                or target is None
                or statuses[coupling.source_cycle_id] is not CycleStatus.OBSERVED
                or statuses[coupling.target_cycle_id] is not CycleStatus.OBSERVED
            ):
                coupling_terms[key] = 0.0
            else:
                coupling_terms[key] = coupling.coupling_term(
                    source.phase_rad, target.phase_rad
                )

        return CoordinationSnapshot(
            timestamp=now,
            observations=MappingProxyType(observations),
            statuses=MappingProxyType(statuses),
            synchronization=MappingProxyType(synchronization),
            coupling_terms=MappingProxyType(coupling_terms),
        )

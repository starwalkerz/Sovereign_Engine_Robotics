"""Explicit synchronization rules and evaluations."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum

from sovereign_robotics.cycles.cycle import CycleObservation
from sovereign_robotics.cycles.phase import circular_distance


class SynchronizationStatus(StrEnum):
    SYNCHRONIZED = "synchronized"
    NOT_SYNCHRONIZED = "not_synchronized"
    MISSING_OBSERVATION = "missing_observation"
    STALE_OBSERVATION = "stale_observation"
    LOW_QUALITY = "low_quality"


@dataclass(frozen=True, slots=True)
class SynchronizationRule:
    """A phase relationship that must hold between two observed cycles."""

    rule_id: str
    first_cycle_id: str
    second_cycle_id: str
    target_phase_offset_rad: float = 0.0
    tolerance_rad: float = 0.1
    max_observation_age_s: float = 0.1
    minimum_quality: float = 0.5

    def __post_init__(self) -> None:
        if not self.rule_id.strip():
            raise ValueError("rule_id must not be empty")
        if not self.first_cycle_id.strip() or not self.second_cycle_id.strip():
            raise ValueError("cycle identifiers must not be empty")
        if self.first_cycle_id == self.second_cycle_id:
            raise ValueError("synchronization requires two distinct cycles")
        if not math.isfinite(self.target_phase_offset_rad):
            raise ValueError("target_phase_offset_rad must be finite")
        if not math.isfinite(self.tolerance_rad) or not 0.0 <= self.tolerance_rad <= math.pi:
            raise ValueError("tolerance_rad must be between zero and pi")
        if not math.isfinite(self.max_observation_age_s) or self.max_observation_age_s < 0:
            raise ValueError("max_observation_age_s must be finite and non-negative")
        if not math.isfinite(self.minimum_quality) or not 0.0 <= self.minimum_quality <= 1.0:
            raise ValueError("minimum_quality must be between zero and one")


@dataclass(frozen=True, slots=True)
class SynchronizationEvaluation:
    rule_id: str
    status: SynchronizationStatus
    phase_error_rad: float | None
    evaluated_at: float
    detail: str


def evaluate_synchronization(
    rule: SynchronizationRule,
    first: CycleObservation | None,
    second: CycleObservation | None,
    *,
    now: float,
) -> SynchronizationEvaluation:
    """Evaluate one rule without modifying observations or issuing commands."""
    if not math.isfinite(now) or now < 0:
        raise ValueError("now must be finite and non-negative")
    if first is None or second is None:
        return SynchronizationEvaluation(
            rule.rule_id, SynchronizationStatus.MISSING_OBSERVATION, None, now,
            "one or both cycle observations are missing",
        )
    if first.cycle_id != rule.first_cycle_id or second.cycle_id != rule.second_cycle_id:
        raise ValueError("observations do not match the synchronization rule")
    if first.timestamp > now or second.timestamp > now:
        raise ValueError("observation timestamp cannot be later than evaluation time")
    if now - first.timestamp > rule.max_observation_age_s or now - second.timestamp > rule.max_observation_age_s:
        return SynchronizationEvaluation(
            rule.rule_id, SynchronizationStatus.STALE_OBSERVATION, None, now,
            "one or both cycle observations are stale",
        )
    if first.quality < rule.minimum_quality or second.quality < rule.minimum_quality:
        return SynchronizationEvaluation(
            rule.rule_id, SynchronizationStatus.LOW_QUALITY, None, now,
            "one or both cycle observations are below the quality threshold",
        )
    expected_second = first.phase_rad + rule.target_phase_offset_rad
    error = circular_distance(second.phase_rad, expected_second)
    status = (
        SynchronizationStatus.SYNCHRONIZED
        if error <= rule.tolerance_rad
        else SynchronizationStatus.NOT_SYNCHRONIZED
    )
    return SynchronizationEvaluation(
        rule.rule_id, status, error, now,
        "phase relationship is within tolerance"
        if status is SynchronizationStatus.SYNCHRONIZED
        else "phase relationship is outside tolerance",
    )

import math

import pytest

from sovereign_robotics.cycles import (
    CycleCoordinator,
    CycleCoupling,
    CycleDefinition,
    CycleObservation,
    CycleStatus,
    SynchronizationRule,
    SynchronizationStatus,
)


def make_coordinator() -> CycleCoordinator:
    coordinator = CycleCoordinator(max_observation_age_s=0.2)
    coordinator.register_cycle(CycleDefinition("left", "Left joint", 2.0))
    coordinator.register_cycle(CycleDefinition("right", "Right joint", 2.0))
    return coordinator


def test_coordinator_keeps_definition_and_observation_separate() -> None:
    coordinator = make_coordinator()
    coordinator.observe(CycleObservation("left", 1.0, 0.25))

    snapshot = coordinator.snapshot(now=1.1)

    assert snapshot.statuses["left"] is CycleStatus.OBSERVED
    assert snapshot.statuses["right"] is CycleStatus.UNKNOWN
    assert snapshot.observations["left"].phase_rad == pytest.approx(0.25)


def test_synchronization_detects_expected_relative_phase() -> None:
    coordinator = make_coordinator()
    coordinator.register_synchronization_rule(
        SynchronizationRule(
            "gripper-window", "left", "right", target_phase_offset_rad=math.pi / 2,
            tolerance_rad=0.05, max_observation_age_s=0.2,
        )
    )
    coordinator.observe(CycleObservation("left", 1.0, 0.2))
    coordinator.observe(CycleObservation("right", 1.0, 0.2 + math.pi / 2 + 0.01))

    result = coordinator.snapshot(now=1.05).synchronization["gripper-window"]

    assert result.status is SynchronizationStatus.SYNCHRONIZED
    assert result.phase_error_rad == pytest.approx(0.01)


def test_stale_observation_is_not_used_for_coupling() -> None:
    coordinator = make_coordinator()
    coordinator.register_coupling(CycleCoupling("left", "right", strength=0.8))
    coordinator.observe(CycleObservation("left", 1.0, 0.0))
    coordinator.observe(CycleObservation("right", 1.0, math.pi / 2))

    snapshot = coordinator.snapshot(now=2.0)

    assert snapshot.statuses["left"] is CycleStatus.STALE
    assert snapshot.coupling_terms["left->right"] == 0.0


def test_rejects_out_of_order_observations() -> None:
    coordinator = make_coordinator()
    coordinator.observe(CycleObservation("left", 2.0, 0.0))

    with pytest.raises(ValueError, match="non-decreasing"):
        coordinator.observe(CycleObservation("left", 1.0, 0.1))


def test_coupling_term_is_analysis_signal_not_actuator_action() -> None:
    coupling = CycleCoupling("left", "right", strength=0.5)
    term = coupling.coupling_term(0.0, math.pi / 2)
    assert term == pytest.approx(-0.5)


def test_rejects_unknown_cycle_registration() -> None:
    coordinator = make_coordinator()
    with pytest.raises(KeyError, match="unknown target"):
        coordinator.register_coupling(CycleCoupling("left", "missing"))

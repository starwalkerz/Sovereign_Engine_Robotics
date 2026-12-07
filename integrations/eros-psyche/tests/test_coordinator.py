from types import SimpleNamespace
import pytest
from sovereign_stirpes import Fingerprint
from sovereign_eros_psyche import (
    EnginePermit, ExecutionMode, Hypothesis, LearningCoordinator, LearningDomain,
    LearningRequest, LearningStatus, Psyche, TestResult,
)


class Engine:
    def __init__(self, autonomous=False): self.autonomous = autonomous
    def authorize_learning(self, request):
        return EnginePermit(True, request.task_id, "robotics", "pick-place", "ctx-hash", 9,
                            ("domain-daemon", "task-daemon"), self.autonomous)


class Generator:
    def generate(self, domain, evidence, llm_view, transformer_view):
        ids = tuple(sorted({r.record_id for r in llm_view.evidence.records + transformer_view.evidence.records}))
        return (Hypothesis("h-1", "candidate", "A testable proposition", "Observed history", ids,
                           "Run a bounded replay", "Expected result"),)


class StubTester:
    def test(self, hypothesis, evidence, permit): return TestResult(True, "passed", {"runs": 3})


class Reviewer:
    def approve(self, hypothesis, evidence): return True


class Reporter:
    def __init__(self): self.events = []
    def record(self, *args): self.events.append(args); return f"record-{len(self.events)}"


def make_lens():
    row = SimpleNamespace(record_id="r1", session_id="s1", clade_hash="clade", created_at="2026-01-01",
        fingerprint=Fingerprint(ranking=("r1",), survivor_set=("r1",), topology_type="test", verdict_codes=("VERDICT_PASS",)),
        payload={"domain_id":"robotics", "context_id":"pick-place", "context_hash":"ctx-hash"})
    return SimpleNamespace(records=(row,))


def test_default_human_mode_waits_for_review_and_reports_to_stirpes():
    reporter = Reporter()
    coordinator = LearningCoordinator(Engine(), make_lens(), Psyche(Generator()), StubTester(),
                                       reviewer=None, reporter=reporter)
    outcomes = coordinator.run(LearningRequest("task-1"))
    assert outcomes[0].status is LearningStatus.PENDING_REVIEW
    assert outcomes[0].stirpes_record_id == "record-1"
    assert len(reporter.events) == 1


def test_human_approval_then_test():
    coordinator = LearningCoordinator(Engine(), make_lens(), Psyche(Generator()), StubTester(),
                                       reviewer=Reviewer(), reporter=Reporter())
    outcomes = coordinator.run(LearningRequest("task-1"))
    assert outcomes[0].status is LearningStatus.TESTED
    assert outcomes[0].test_result.passed


def test_autonomous_mode_requires_engine_permission():
    coordinator = LearningCoordinator(Engine(False), make_lens(), Psyche(Generator()), StubTester(),
                                       reporter=Reporter())
    with pytest.raises(PermissionError):
        coordinator.run(LearningRequest("task-1", execution_mode=ExecutionMode.AUTONOMOUS))


def test_autonomous_mode_runs_when_explicitly_authorized():
    coordinator = LearningCoordinator(Engine(True), make_lens(), Psyche(Generator()), StubTester(),
                                       reporter=Reporter())
    outcomes = coordinator.run(LearningRequest("task-1", domain=LearningDomain.NEW_PROPOSITION,
                                               execution_mode=ExecutionMode.AUTONOMOUS))
    assert outcomes[0].status is LearningStatus.TESTED

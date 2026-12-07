from sovereign_stirpes import InMemorySettlementStore, StirpesRecorder
from sovereign_eros_psyche import (
    EnginePermit, ExecutionMode, Hypothesis, LearningDomain, LearningRequest,
    LearningStatus, ScopeMode, TestResult, StirpesLearningReporter,
)


def test_learning_outcome_is_written_as_stirpes_record():
    recorder = StirpesRecorder(store=InMemorySettlementStore())
    reporter = StirpesLearningReporter(recorder)
    request = LearningRequest("task-1", LearningDomain.NEW_PROPOSITION, ScopeMode.SYNTHESIS, ExecutionMode.HUMAN)
    permit = EnginePermit(True, "task-1", "robotics", "pick-place", "hash", 2, ("daemon",))
    hypothesis = Hypothesis("h1", "new approach", "Try a new approach", "Observed novelty", ("e1",), "replay", "works")
    record_id = reporter.record(request, permit, hypothesis, LearningStatus.TESTED,
                                TestResult(True, "passed"), "passed")
    stored = recorder.records()[0]
    assert record_id == stored.record_id
    assert stored.payload["event_type"] == "learning_outcome"
    assert stored.payload["context_hash"] == "hash"
    assert stored.fingerprint.topology_type == "eros_psyche_learning"

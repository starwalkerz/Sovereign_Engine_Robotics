"""Adapter that writes learning outcomes back through the existing Stirpes recorder."""
from __future__ import annotations

class StirpesLearningReporter:
    def __init__(self, recorder) -> None:
        if not callable(getattr(recorder, "record", None)):
            raise TypeError("recorder must expose record(fingerprint, session_id, payload)")
        self._recorder = recorder

    def record(self, request, permit, hypothesis, status, result, reason):
        # Lazy import keeps this package importable without Stirpes installed.
        from sovereign_stirpes.adapters import mapping_artifact
        verdict = "VERDICT_PASS" if result is not None and result.passed else (
            "VERDICT_REJECTED" if status.value in {"rejected", "test_failed", "blocked"} else None
        )
        fingerprint = mapping_artifact({
            "ranking": list(hypothesis.evidence_ids),
            "survivor_set": list(hypothesis.evidence_ids),
            "topology_type": "eros_psyche_learning",
            "topology": [("hypothesis", hypothesis.hypothesis_id), ("status", status.value)],
            "verdict_codes": [verdict] if verdict else [],
            "metadata": {
                "learning_domain": request.domain.value,
                "scope_mode": request.scope_mode.value,
                "execution_mode": request.execution_mode.value,
                "task_id": permit.task_id,
                "domain_id": permit.domain_id,
                "context_id": permit.context_id,
                "context_hash": permit.context_hash,
                "hypothesis_id": hypothesis.hypothesis_id,
            },
        }, source="eros_psyche")
        payload = {
            "event_type": "learning_outcome", "learning_domain": request.domain.value,
            "scope_mode": request.scope_mode.value, "execution_mode": request.execution_mode.value,
            "task_id": permit.task_id, "domain_id": permit.domain_id,
            "context_id": permit.context_id, "context_hash": permit.context_hash,
            "state_revision": permit.state_revision,
            "consulted_daemons": list(permit.consulted_daemons),
            "hypothesis": {
                "id": hypothesis.hypothesis_id, "title": hypothesis.title,
                "statement": hypothesis.statement, "rationale": hypothesis.rationale,
                "evidence_ids": list(hypothesis.evidence_ids),
                "proposed_test": hypothesis.proposed_test,
                "expected_observation": hypothesis.expected_observation,
                "risk_notes": hypothesis.risk_notes,
            },
            "status": status.value, "reason": reason,
            "test_result": None if result is None else {
                "passed": result.passed, "summary": result.summary,
                "metrics": dict(result.metrics), "evidence_ids": list(result.evidence_ids),
            },
        }
        record = self._recorder.record(fingerprint, session_id=permit.task_id, payload=payload)
        return record.record_id

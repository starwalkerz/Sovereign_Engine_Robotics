"""Orchestrates the deterministic upstream learning cycle."""
from __future__ import annotations
from .contracts import (ExecutionMode, LearningOutcome, LearningStatus, ScopeMode)
from .eros import Eros
from .psyche import Psyche
from .scopes import resolve_scopes


class LearningCoordinator:
    def __init__(self, engine_boundary, stirpes_lens, psyche: Psyche,
                 tester=None, reviewer=None, reporter=None, scope_root=None) -> None:
        self._engine = engine_boundary
        self._eros = Eros(stirpes_lens)
        self._psyche = psyche
        self._tester = tester
        self._reviewer = reviewer
        if reporter is None:
            raise ValueError("a Stirpes learning reporter is required")
        self._reporter = reporter
        self._scope_root = scope_root

    def run(self, request):
        # The engine resolves the live task, domain, context and daemon consultation.
        permit = self._engine.authorize_learning(request)
        from .contracts import EnginePermit
        if not isinstance(permit, EnginePermit):
            raise TypeError("main engine boundary must return EnginePermit")
        if not permit.authorized:
            return tuple()
        if permit.task_id != request.task_id:
            raise PermissionError("engine permit task does not match request")
        if not permit.consulted_daemons:
            raise PermissionError("engine permit lacks consulting-daemon attestations")
        if request.execution_mode is ExecutionMode.AUTONOMOUS and not permit.autonomous_learning:
            raise PermissionError("autonomous learning is not authorized by the main engine")
        llm_scope, transformer_scope = resolve_scopes(request.scope_mode, self._scope_root)
        evidence = self._eros.inspect(permit, request.max_evidence)
        llm_view, transformer_view = self._psyche.sisters(evidence, llm_scope, transformer_scope)
        hypotheses = self._psyche.form_hypotheses(request.domain, evidence, llm_view, transformer_view)
        outcomes = []
        for hypothesis in hypotheses:
            status = LearningStatus.PENDING_REVIEW
            result = None
            reason = "Awaiting human review."
            if request.execution_mode is ExecutionMode.HUMAN:
                if self._reviewer is None:
                    pass
                elif not self._reviewer.approve(hypothesis, evidence):
                    status, reason = LearningStatus.REJECTED, "Human reviewer declined the hypothesis."
                else:
                    status, result, reason = self._test(hypothesis, evidence, permit)
            else:
                status, result, reason = self._test(hypothesis, evidence, permit)
            record_id = self._reporter.record(request, permit, hypothesis, status, result, reason)
            outcomes.append(LearningOutcome(hypothesis, status, result, reason, record_id))
        return tuple(outcomes)

    def _test(self, hypothesis, evidence, permit):
        if self._tester is None:
            return LearningStatus.BLOCKED, None, "No authorized hypothesis test runner is configured."
        result = self._tester.test(hypothesis, evidence, permit)
        from .contracts import TestResult
        if not isinstance(result, TestResult):
            raise TypeError("tester must return TestResult")
        return (LearningStatus.TESTED if result.passed else LearningStatus.TEST_FAILED,
                result, result.summary)

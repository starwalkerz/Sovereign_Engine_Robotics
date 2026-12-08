"""Transport-neutral contracts for the optional Eros/Psyche learning facility."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping, Protocol
from types import MappingProxyType


class LearningDomain(str, Enum):
    CONTINUOUS_IMPROVEMENT = "continuous_improvement"
    NEW_PROPOSITION = "new_proposition"


class ScopeMode(str, Enum):
    SYNTHESIS = "synthesis"
    INDEPENDENT = "independent"


class ExecutionMode(str, Enum):
    HUMAN = "human"
    AUTONOMOUS = "autonomous"


class LearningStatus(str, Enum):
    PENDING_REVIEW = "pending_review"
    REJECTED = "rejected"
    TESTED = "tested"
    TEST_FAILED = "test_failed"
    BLOCKED = "blocked"


@dataclass(frozen=True, slots=True)
class LearningRequest:
    task_id: str
    domain: LearningDomain = LearningDomain.CONTINUOUS_IMPROVEMENT
    scope_mode: ScopeMode = ScopeMode.SYNTHESIS
    execution_mode: ExecutionMode = ExecutionMode.HUMAN
    max_evidence: int = 200

    def __post_init__(self) -> None:
        if not isinstance(self.task_id, str) or not self.task_id.strip():
            raise ValueError("task_id must be non-empty")
        if not isinstance(self.domain, LearningDomain):
            raise TypeError("domain must be LearningDomain")
        if not isinstance(self.scope_mode, ScopeMode):
            raise TypeError("scope_mode must be ScopeMode")
        if not isinstance(self.execution_mode, ExecutionMode):
            raise TypeError("execution_mode must be ExecutionMode")
        if isinstance(self.max_evidence, bool) or not isinstance(self.max_evidence, int) or not 1 <= self.max_evidence <= 2000:
            raise ValueError("max_evidence must be between 1 and 2000")


@dataclass(frozen=True, slots=True)
class EnginePermit:
    """Trusted host-supplied authorization context for one learning request.

    This dataclass is not cryptographically signed and is not a security token.
    The host adapter must resolve the live task and consulting-daemon decisions.
    Never accept an EnginePermit produced by an untrusted plugin as proof of
    authorization to the main Sovereign Engine. The learning integration's
    outputs remain proposals and must return to Sovereign for approval.
    """
    authorized: bool
    task_id: str
    domain_id: str
    context_id: str
    context_hash: str
    state_revision: int
    consulted_daemons: tuple[str, ...]
    autonomous_learning: bool = False
    reason_code: str = ""

    def __post_init__(self) -> None:
        for name in ("task_id", "domain_id", "context_id", "context_hash"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be non-empty")
        if isinstance(self.state_revision, bool) or not isinstance(self.state_revision, int) or self.state_revision < 0:
            raise ValueError("state_revision must be a non-negative integer")
        if not isinstance(self.authorized, bool) or not isinstance(self.autonomous_learning, bool):
            raise ValueError("authorization flags must be booleans")
        daemons = tuple(self.consulted_daemons)
        if any(not isinstance(item, str) or not item.strip() for item in daemons):
            raise ValueError("consulted_daemons must contain non-empty identifiers")
        object.__setattr__(self, "consulted_daemons", daemons)


class EngineBoundary(Protocol):
    """Adapter to the main engine's deterministic task/daemon authorization."""
    def authorize_learning(self, request: LearningRequest) -> EnginePermit: ...


@dataclass(frozen=True, slots=True)
class ScopeProfile:
    name: str
    role: str
    description: str
    instructions: str
    allowed_clades: tuple[str, ...] = ()
    excluded_clades: tuple[str, ...] = ()
    allowed_sessions: tuple[str, ...] = ()
    excluded_sessions: tuple[str, ...] = ()
    max_records: int = 200

    def __post_init__(self) -> None:
        for key in ("name", "role", "description", "instructions"):
            if not getattr(self, key).strip():
                raise ValueError(f"{key} must be non-empty")
        if self.role not in {"llm", "transformer"}:
            raise ValueError("role must be llm or transformer")
        if isinstance(self.max_records, bool) or not isinstance(self.max_records, int) or not 1 <= self.max_records <= 2000:
            raise ValueError("max_records must be between 1 and 2000")
        for key in ("allowed_clades", "excluded_clades", "allowed_sessions", "excluded_sessions"):
            object.__setattr__(self, key, tuple(sorted(set(getattr(self, key)))))


@dataclass(frozen=True, slots=True)
class EvidenceRecord:
    record_id: str
    session_id: str
    clade_hash: str
    created_at: str
    topology_type: str
    verdict_codes: tuple[str, ...]
    payload: Mapping[str, Any] = field(default_factory=dict)
    fingerprint: Any = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "verdict_codes", tuple(self.verdict_codes))
        object.__setattr__(self, "payload", MappingProxyType(dict(self.payload)))


@dataclass(frozen=True, slots=True)
class EvidenceBundle:
    task_id: str
    domain_id: str
    context_id: str
    context_hash: str
    state_revision: int
    consulted_daemons: tuple[str, ...]
    records: tuple[EvidenceRecord, ...]
    clade_census: Mapping[str, int]
    transitions: tuple[tuple[str, str], ...]
    lineage_tree: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "records", tuple(self.records))
        object.__setattr__(self, "consulted_daemons", tuple(self.consulted_daemons))
        object.__setattr__(self, "clade_census", MappingProxyType(dict(self.clade_census)))
        object.__setattr__(self, "transitions", tuple(self.transitions))
        object.__setattr__(self, "lineage_tree", MappingProxyType(dict(self.lineage_tree)))


@dataclass(frozen=True, slots=True)
class SisterView:
    role: str
    scope_name: str
    instructions: str
    evidence: EvidenceBundle


@dataclass(frozen=True, slots=True)
class Hypothesis:
    hypothesis_id: str
    title: str
    statement: str
    rationale: str
    evidence_ids: tuple[str, ...]
    proposed_test: str
    expected_observation: str
    risk_notes: str = ""

    def __post_init__(self) -> None:
        for key in ("hypothesis_id", "title", "statement", "rationale", "proposed_test", "expected_observation"):
            if not getattr(self, key).strip():
                raise ValueError(f"{key} must be non-empty")
        evidence_ids = tuple(sorted(set(self.evidence_ids)))
        if not evidence_ids or any(not isinstance(item, str) or not item.strip() for item in evidence_ids):
            raise ValueError("hypotheses must cite at least one non-empty evidence ID")
        object.__setattr__(self, "evidence_ids", evidence_ids)


@dataclass(frozen=True, slots=True)
class TestResult:
    __test__ = False
    passed: bool
    summary: str
    metrics: Mapping[str, Any] = field(default_factory=dict)
    evidence_ids: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class LearningOutcome:
    hypothesis: Hypothesis
    status: LearningStatus
    test_result: TestResult | None = None
    reason: str = ""
    stirpes_record_id: str | None = None


class HypothesisGenerator(Protocol):
    def generate(self, domain: LearningDomain, evidence: EvidenceBundle,
                 llm_view: SisterView, transformer_view: SisterView) -> tuple[Hypothesis, ...]: ...


class HypothesisTester(Protocol):
    def test(self, hypothesis: Hypothesis, evidence: EvidenceBundle,
             permit: EnginePermit) -> TestResult: ...


class HumanReviewer(Protocol):
    def approve(self, hypothesis: Hypothesis, evidence: EvidenceBundle) -> bool: ...


class LearningReporter(Protocol):
    def record(self, request: LearningRequest, permit: EnginePermit,
               hypothesis: Hypothesis, status: LearningStatus,
               result: TestResult | None, reason: str) -> str: ...

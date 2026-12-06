
"""Typed relationships between causal events."""

from dataclasses import dataclass
from enum import Enum


class RelationType(str, Enum):
    TEMPORAL = "temporal"
    DEPENDENCY = "dependency"
    OVERLAP = "overlap"
    CAUSAL_HYPOTHESIS = "causal_hypothesis"


class EpistemicStatus(str, Enum):
    OBSERVED = "observed"
    TEMPORALLY_ORDERED = "temporally_ordered"
    CANDIDATE = "candidate"
    SUPPORTED = "supported"
    VALIDATED = "validated"
    REJECTED = "rejected"


@dataclass(frozen=True)
class CausalRelation:
    source: str
    target: str
    relation_type: RelationType
    status: EpistemicStatus
    evidence: tuple[str, ...] = ()
    confidence: float | None = None

    def __post_init__(self):
        if self.source == self.target:
            raise ValueError("Self-relations are not permitted")
        if self.confidence is not None:
            if not 0 <= self.confidence <= 1:
                raise ValueError("confidence must be between 0 and 1")

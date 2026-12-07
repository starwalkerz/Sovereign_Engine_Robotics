"""Optional upstream learning facility: Eros observes, Psyche hypothesizes."""
from .contracts import (
    EnginePermit, ExecutionMode, EvidenceBundle, EvidenceRecord, Hypothesis,
    LearningDomain, LearningOutcome, LearningRequest, LearningStatus, ScopeMode,
    ScopeProfile, SisterView, TestResult,
)
from .coordinator import LearningCoordinator
from .eros import Eros
from .psyche import Psyche
from .reporting import StirpesLearningReporter
from .scopes import load_scope, resolve_scopes

__all__ = [name for name in globals() if not name.startswith("_")]
__version__ = "0.1.0"

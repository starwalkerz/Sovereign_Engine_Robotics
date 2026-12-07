"""Optional external Haystack service adapter for Sovereign Engine."""

from .client import HaystackClient, HaystackServiceError
from .config import HaystackConfig
from .ensemble import InterpreterDisagreement, InterpreterEnsemble
from .interpreter import HaystackInterpreter

__all__ = [
    "HaystackClient",
    "HaystackConfig",
    "HaystackInterpreter",
    "HaystackServiceError",
    "InterpreterDisagreement",
    "InterpreterEnsemble",
]

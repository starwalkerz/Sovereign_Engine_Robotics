
"""Domain-independent causal event representation."""

from dataclasses import dataclass, field
from typing import Any, Mapping


@dataclass(frozen=True)
class CausalEvent:
    event_id: str
    state: Mapping[str, Any] = field(default_factory=dict)
    timestamp: float | None = None
    measure: float = 1.0
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.event_id:
            raise ValueError("event_id cannot be empty")
        if self.measure < 0:
            raise ValueError("measure cannot be negative")

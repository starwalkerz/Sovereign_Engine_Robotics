
"""Durable persistence adapters for Sovereign runtime."""

from sovereign.runtime.persistence.execution_journal import (
    JournalAction,
    JournalRun,
    JournalStartResult,
    SQLiteExecutionJournal,
)
from sovereign.runtime.persistence.reservations import (
    BackendReservationState,
    BackendReservationStatus,
    DurableReservationManager,
    IdempotentResourceBackend,
)

__all__ = [
    "BackendReservationState",
    "BackendReservationStatus",
    "DurableReservationManager",
    "IdempotentResourceBackend",
    "JournalAction",
    "JournalRun",
    "JournalStartResult",
    "SQLiteExecutionJournal",
    "SQLiteExecutionRecorder",
]


def __getattr__(name: str):
    """Lazily expose the recorder to avoid a runtime import cycle."""
    if name == "SQLiteExecutionRecorder":
        from sovereign.runtime.persistence.sqlite_store import SQLiteExecutionRecorder

        return SQLiteExecutionRecorder
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

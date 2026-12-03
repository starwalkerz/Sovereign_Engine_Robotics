"""KAIROS-compatible scheduling boundary without a hard package dependency."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol

class CycleCoordinator(Protocol):
    def register_cycle(self, *args, **kwargs): ...
    def tick(self, *args, **kwargs): ...

@dataclass(frozen=True)
class TwinCycleSchedule:
    reasoning_hz: float = 2.0
    meta_hz: float = 0.5
    def __post_init__(self):
        if self.reasoning_hz <= 0 or self.meta_hz <= 0: raise ValueError("cycle frequencies must be positive")
        if self.meta_hz > self.reasoning_hz: raise ValueError("meta cycle should not run faster than reasoning cycle by default")

class CycleScheduler:
    """Translate desired cycle rates into deterministic due-time checks.

    The host Kairos clock calls `due()`; this adapter does not create threads,
    timers or hard-real-time guarantees.
    """
    def __init__(self, schedule: TwinCycleSchedule = TwinCycleSchedule()):
        self.schedule = schedule
        self._last_reasoning: float | None = None
        self._last_meta: float | None = None
    def due(self, now: float) -> tuple[bool, bool]:
        if now < 0: raise ValueError("now must be non-negative")
        r_period, m_period = 1.0 / self.schedule.reasoning_hz, 1.0 / self.schedule.meta_hz
        run_r = self._last_reasoning is None or now - self._last_reasoning >= r_period
        run_m = self._last_meta is None or now - self._last_meta >= m_period
        if run_r: self._last_reasoning = now
        if run_m: self._last_meta = now
        return run_r, run_m

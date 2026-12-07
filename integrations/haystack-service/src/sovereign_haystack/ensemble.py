"""Explicit composition policies for local and external interpreters."""

from __future__ import annotations

import json
from typing import Any


class InterpreterDisagreement(RuntimeError):
    """Two configured interpreters returned different structured proposals."""


class InterpreterEnsemble:
    """Compose interpreters without silently merging or privileging proposals.

    ``primary_fallback`` uses the fallback only when the primary raises.
    ``consensus`` calls both and returns a proposal only when their normalized
    JSON outputs are exactly equal. A disagreement fails closed for host review.
    """

    def __init__(self, primary: Any, secondary: Any, *, mode: str = "primary_fallback") -> None:
        if mode not in {"primary_fallback", "consensus"}:
            raise ValueError("mode must be 'primary_fallback' or 'consensus'")
        if not callable(getattr(primary, "interpret", None)):
            raise TypeError("primary must implement interpret(skill, context, task)")
        if not callable(getattr(secondary, "interpret", None)):
            raise TypeError("secondary must implement interpret(skill, context, task)")
        self._primary = primary
        self._secondary = secondary
        self._mode = mode

    def interpret(self, skill: Any, context: Any, task: Any) -> dict[str, Any]:
        if self._mode == "primary_fallback":
            try:
                result = self._primary.interpret(skill, context, task)
            except Exception:
                result = self._secondary.interpret(skill, context, task)
            return _require_object(result)

        first = _require_object(self._primary.interpret(skill, context, task))
        second = _require_object(self._secondary.interpret(skill, context, task))
        if _canonical(first) != _canonical(second):
            raise InterpreterDisagreement(
                "local and external interpreters disagreed; proposal requires host review"
            )
        return first


def _require_object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise TypeError("interpreter must return a JSON object")
    return value


def _canonical(value: dict[str, Any]) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

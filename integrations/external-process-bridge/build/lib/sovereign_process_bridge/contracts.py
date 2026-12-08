"""Configuration and wire-contract validation for external action workers."""
from __future__ import annotations

from dataclasses import dataclass, field
import math
from types import MappingProxyType
from typing import Mapping


PROTOCOL_VERSION = 1


@dataclass(frozen=True, slots=True)
class ProcessSpec:
    """One explicitly configured external worker command.

    ``command`` is an argv tuple, never a shell command. ``env`` is the complete
    child environment; the parent environment is not inherited implicitly.
    Deploy the worker under a separate OS identity/container for real isolation.
    """

    command: tuple[str, ...]
    timeout_seconds: float = 30.0
    max_request_bytes: int = 1_000_000
    max_response_bytes: int = 1_000_000
    cwd: str | None = None
    env: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if isinstance(self.command, (str, bytes)):
            raise TypeError("command must be an argv sequence, not a string")
        command = tuple(self.command)
        if not command or any(not isinstance(part, str) or not part.strip() for part in command):
            raise ValueError("command must contain non-empty argv strings")
        if any("\x00" in part for part in command):
            raise ValueError("command arguments must not contain NUL")
        if (isinstance(self.timeout_seconds, bool)
                or not isinstance(self.timeout_seconds, (int, float))
                or not math.isfinite(self.timeout_seconds)
                or self.timeout_seconds <= 0):
            raise ValueError("timeout_seconds must be a finite positive number")
        for name in ("max_request_bytes", "max_response_bytes"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{name} must be a positive integer")
        if self.cwd is not None and (not isinstance(self.cwd, str) or not self.cwd.strip()):
            raise ValueError("cwd must be a non-empty path or None")
        clean_env: dict[str, str] = {}
        for key, value in dict(self.env).items():
            if not isinstance(key, str) or not key or "=" in key or "\x00" in key:
                raise ValueError("environment variable names are invalid")
            if not isinstance(value, str) or "\x00" in value:
                raise ValueError("environment variable values must be strings without NUL")
            clean_env[key] = value
        object.__setattr__(self, "command", command)
        object.__setattr__(self, "env", MappingProxyType(clean_env))

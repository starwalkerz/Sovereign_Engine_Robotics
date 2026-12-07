"""Explicit privilege gate for sensitive lens queries."""
from dataclasses import dataclass
import hmac

@dataclass(frozen=True)
class RevealGate:
    token: str

    def __post_init__(self):
        if not self.token:
            raise ValueError("RevealGate token must be non-empty")

    def authorize(self, provided):
        if provided is None:
            return False
        return hmac.compare_digest(self.token.encode("utf-8"), str(provided).encode("utf-8"))

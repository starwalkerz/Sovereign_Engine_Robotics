"""Environment-based configuration for the optional prime-rl adapter."""
from __future__ import annotations

import os
from dataclasses import dataclass

from .client import PrimeRLClient


@dataclass(frozen=True, slots=True)
class PrimeRLConfig:
    base_url: str
    model: str
    api_key: str | None = None
    timeout_seconds: int = 120
    max_response_bytes: int = 8_000_000

    @classmethod
    def from_env(cls) -> "PrimeRLConfig":
        base_url = os.environ.get("SOVEREIGN_PRIME_RL_BASE_URL", "").strip()
        model = os.environ.get("SOVEREIGN_PRIME_RL_MODEL", "").strip()
        if not base_url:
            raise ValueError("SOVEREIGN_PRIME_RL_BASE_URL is required")
        if not model:
            raise ValueError("SOVEREIGN_PRIME_RL_MODEL is required")
        timeout = int(os.environ.get("SOVEREIGN_PRIME_RL_TIMEOUT", "120"))
        max_bytes = int(os.environ.get("SOVEREIGN_PRIME_RL_MAX_RESPONSE_BYTES", "8000000"))
        return cls(
            base_url=base_url,
            model=model,
            api_key=os.environ.get("SOVEREIGN_PRIME_RL_API_KEY") or None,
            timeout_seconds=timeout,
            max_response_bytes=max_bytes,
        )

    def create_client(self) -> PrimeRLClient:
        return PrimeRLClient(
            self.base_url,
            model=self.model,
            api_key=self.api_key,
            timeout_seconds=self.timeout_seconds,
            max_response_bytes=self.max_response_bytes,
        )

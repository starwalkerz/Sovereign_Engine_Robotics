"""Environment-based configuration helpers; secrets are never persisted."""

from __future__ import annotations

import os
from dataclasses import dataclass

from .client import HaystackClient


@dataclass(frozen=True, slots=True)
class HaystackConfig:
    endpoint_url: str
    model: str
    api_key: str | None = None
    timeout_seconds: int = 180

    def create_client(self) -> HaystackClient:
        return HaystackClient(
            self.endpoint_url,
            model=self.model,
            api_key=self.api_key,
            timeout_seconds=self.timeout_seconds,
        )

    @classmethod
    def from_env(cls) -> "HaystackConfig":
        endpoint = os.environ.get("SOVEREIGN_HAYSTACK_CHAT_URL", "").strip()
        model = os.environ.get("SOVEREIGN_HAYSTACK_MODEL", "").strip()
        if not endpoint or not model:
            raise ValueError(
                "set SOVEREIGN_HAYSTACK_CHAT_URL and SOVEREIGN_HAYSTACK_MODEL"
            )
        timeout_text = os.environ.get("SOVEREIGN_HAYSTACK_TIMEOUT", "180")
        try:
            timeout = int(timeout_text)
        except ValueError as exc:
            raise ValueError("SOVEREIGN_HAYSTACK_TIMEOUT must be an integer") from exc
        return cls(
            endpoint_url=endpoint,
            model=model,
            api_key=os.environ.get("SOVEREIGN_HAYSTACK_API_KEY") or None,
            timeout_seconds=timeout,
        )

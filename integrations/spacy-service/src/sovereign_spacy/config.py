"""Environment-based endpoint configuration."""
from __future__ import annotations

import os
from dataclasses import dataclass

from .client import SpaCyServiceClient


@dataclass(frozen=True, slots=True)
class SpaCyServiceConfig:
    endpoint_url: str
    api_key: str | None = None
    timeout_seconds: int = 30
    max_response_bytes: int = 2_000_000
    max_text_characters: int = 100_000

    def create_client(self) -> SpaCyServiceClient:
        return SpaCyServiceClient(
            self.endpoint_url,
            api_key=self.api_key,
            timeout_seconds=self.timeout_seconds,
            max_response_bytes=self.max_response_bytes,
            max_text_characters=self.max_text_characters,
        )

    @classmethod
    def from_env(cls) -> "SpaCyServiceConfig":
        endpoint = os.environ.get("SOVEREIGN_SPACY_API_URL", "").strip()
        if not endpoint:
            raise ValueError("set SOVEREIGN_SPACY_API_URL to the external service endpoint")
        try:
            timeout = int(os.environ.get("SOVEREIGN_SPACY_TIMEOUT", "30"))
            max_bytes = int(os.environ.get("SOVEREIGN_SPACY_MAX_RESPONSE_BYTES", "2000000"))
            max_chars = int(os.environ.get("SOVEREIGN_SPACY_MAX_TEXT_CHARACTERS", "100000"))
        except ValueError as exc:
            raise ValueError("spaCy service limits must be integers") from exc
        return cls(
            endpoint_url=endpoint,
            api_key=os.environ.get("SOVEREIGN_SPACY_API_KEY") or None,
            timeout_seconds=timeout,
            max_response_bytes=max_bytes,
            max_text_characters=max_chars,
        )

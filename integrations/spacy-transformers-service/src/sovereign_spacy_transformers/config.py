"""Environment-based configuration for the remote service client."""
from __future__ import annotations

import os
from dataclasses import dataclass

from .client import SpaCyTransformersClient


@dataclass(frozen=True, slots=True)
class SpaCyTransformersConfig:
    endpoint_url: str
    model: str | None = None
    api_key: str | None = None
    timeout_seconds: int = 120
    max_response_bytes: int = 16_000_000
    max_text_characters: int = 100_000

    def create_client(self) -> SpaCyTransformersClient:
        return SpaCyTransformersClient(
            self.endpoint_url,
            model=self.model,
            api_key=self.api_key,
            timeout_seconds=self.timeout_seconds,
            max_response_bytes=self.max_response_bytes,
            max_text_characters=self.max_text_characters,
        )

    @classmethod
    def from_env(cls) -> "SpaCyTransformersConfig":
        endpoint = os.environ.get("SOVEREIGN_SPACY_TRANSFORMERS_API_URL", "").strip()
        if not endpoint:
            raise ValueError("set SOVEREIGN_SPACY_TRANSFORMERS_API_URL to the external endpoint")
        try:
            timeout = int(os.environ.get("SOVEREIGN_SPACY_TRANSFORMERS_TIMEOUT", "120"))
            max_bytes = int(os.environ.get("SOVEREIGN_SPACY_TRANSFORMERS_MAX_RESPONSE_BYTES", "16000000"))
            max_chars = int(os.environ.get("SOVEREIGN_SPACY_TRANSFORMERS_MAX_TEXT_CHARACTERS", "100000"))
        except ValueError as exc:
            raise ValueError("spaCy-transformers limits must be integers") from exc
        return cls(
            endpoint_url=endpoint,
            model=os.environ.get("SOVEREIGN_SPACY_TRANSFORMERS_MODEL") or None,
            api_key=os.environ.get("SOVEREIGN_SPACY_TRANSFORMERS_API_KEY") or None,
            timeout_seconds=timeout,
            max_response_bytes=max_bytes,
            max_text_characters=max_chars,
        )

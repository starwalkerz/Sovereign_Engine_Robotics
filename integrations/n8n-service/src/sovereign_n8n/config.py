"""Environment-based configuration for the optional external n8n adapter."""
from __future__ import annotations

import os
from dataclasses import dataclass

from .client import N8nClient
from .models import WorkflowContract, WorkflowRegistry


@dataclass(frozen=True, slots=True)
class N8nConfig:
    api_base_url: str
    api_key: str
    webhook_base_url: str | None = None
    timeout_seconds: int = 30
    max_response_bytes: int = 8_000_000

    @classmethod
    def from_env(cls) -> "N8nConfig":
        api_base = os.environ.get("SOVEREIGN_N8N_API_BASE_URL", "").strip()
        api_key = os.environ.get("SOVEREIGN_N8N_API_KEY", "").strip()
        if not api_base:
            raise ValueError("SOVEREIGN_N8N_API_BASE_URL is required")
        if not api_key:
            raise ValueError("SOVEREIGN_N8N_API_KEY is required")
        timeout = int(os.environ.get("SOVEREIGN_N8N_TIMEOUT", "30"))
        max_bytes = int(os.environ.get("SOVEREIGN_N8N_MAX_RESPONSE_BYTES", "8000000"))
        webhook_base = os.environ.get("SOVEREIGN_N8N_WEBHOOK_BASE_URL") or None
        return cls(api_base, api_key, webhook_base, timeout, max_bytes)

    def create_client(self, *, registry: WorkflowRegistry | None = None) -> N8nClient:
        return N8nClient(
            self.api_base_url,
            self.api_key,
            webhook_base_url=self.webhook_base_url,
            registry=registry,
            timeout_seconds=self.timeout_seconds,
            max_response_bytes=self.max_response_bytes,
        )

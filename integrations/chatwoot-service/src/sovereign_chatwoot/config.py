"""Operator-supplied Chatwoot configuration."""
from __future__ import annotations
from dataclasses import dataclass
import os
from urllib.parse import urlsplit

@dataclass(frozen=True, slots=True)
class ChatwootConfig:
    base_url: str
    account_id: str
    api_token: str
    timeout_seconds: float = 20.0
    max_response_bytes: int = 2_000_000

    def __post_init__(self) -> None:
        parsed = urlsplit(self.base_url)
        if parsed.scheme not in {"https", "http"} or not parsed.netloc or parsed.query or parsed.fragment:
            raise ValueError("Chatwoot base URL must be an absolute HTTP(S) URL without query or fragment")
        if parsed.username or parsed.password:
            raise ValueError("credentials must not be embedded in the Chatwoot URL")
        if not self.account_id or not self.account_id.isdigit():
            raise ValueError("account_id must be a positive numeric Chatwoot account ID")
        if not self.api_token:
            raise ValueError("Chatwoot API token is required")
        if self.timeout_seconds <= 0 or self.max_response_bytes < 1:
            raise ValueError("timeout and response limit must be positive")

    @classmethod
    def from_env(cls) -> "ChatwootConfig":
        return cls(
            base_url=os.environ.get("SOVEREIGN_CHATWOOT_BASE_URL", "").rstrip("/"),
            account_id=os.environ.get("SOVEREIGN_CHATWOOT_ACCOUNT_ID", ""),
            api_token=os.environ.get("SOVEREIGN_CHATWOOT_API_TOKEN", ""),
            timeout_seconds=float(os.environ.get("SOVEREIGN_CHATWOOT_TIMEOUT", "20")),
            max_response_bytes=int(os.environ.get("SOVEREIGN_CHATWOOT_MAX_RESPONSE_BYTES", "2000000")),
        )

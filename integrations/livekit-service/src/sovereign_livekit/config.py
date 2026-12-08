"""Operator-supplied LiveKit server configuration."""
from __future__ import annotations
from dataclasses import dataclass
import os
from urllib.parse import urlsplit

@dataclass(frozen=True, slots=True)
class LiveKitConfig:
    url: str
    api_key: str
    api_secret: str
    timeout_seconds: float = 20.0
    max_response_bytes: int = 2_000_000

    def __post_init__(self) -> None:
        parsed=urlsplit(self.url)
        if parsed.scheme not in {"https", "http"} or not parsed.netloc or parsed.query or parsed.fragment:
            raise ValueError("LiveKit URL must be an absolute HTTP(S) URL without query or fragment")
        if parsed.username or parsed.password: raise ValueError("credentials must not be embedded in LiveKit URL")
        if not self.api_key or not self.api_secret: raise ValueError("LiveKit API key and secret are required")
        if self.timeout_seconds <= 0 or self.max_response_bytes < 1: raise ValueError("timeout and response limit must be positive")

    @classmethod
    def from_env(cls) -> "LiveKitConfig":
        return cls(
            url=os.environ.get("SOVEREIGN_LIVEKIT_URL", "").rstrip("/"),
            api_key=os.environ.get("SOVEREIGN_LIVEKIT_API_KEY", ""),
            api_secret=os.environ.get("SOVEREIGN_LIVEKIT_API_SECRET", ""),
            timeout_seconds=float(os.environ.get("SOVEREIGN_LIVEKIT_TIMEOUT", "20")),
            max_response_bytes=int(os.environ.get("SOVEREIGN_LIVEKIT_MAX_RESPONSE_BYTES", "2000000")),
        )

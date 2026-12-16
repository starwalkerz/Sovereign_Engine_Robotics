
import os
from dataclasses import dataclass
from urllib.parse import urlsplit


@dataclass(frozen=True)
class ServiceConfig:
    base_url: str
    bearer_token: str | None = None
    timeout_seconds: float = 30.0

    def __post_init__(self):
        parsed = urlsplit(self.base_url)

        if parsed.scheme not in ("http", "https"):
            raise ValueError("Service URL must use HTTP or HTTPS")

        if not parsed.netloc:
            raise ValueError("Service URL must include a host")

        if parsed.query or parsed.fragment:
            raise ValueError("Service base URL cannot contain query or fragment")

        if self.timeout_seconds <= 0:
            raise ValueError("Timeout must be positive")

    @classmethod
    def from_env(cls):
        base_url = os.environ.get("AB_PEDAGOGY_SERVICE_URL")

        if not base_url:
            raise ValueError(
                "AB_PEDAGOGY_SERVICE_URL is not configured"
            )

        return cls(
            base_url=base_url.rstrip("/"),
            bearer_token=os.environ.get(
                "AB_PEDAGOGY_SERVICE_TOKEN"
            ),
            timeout_seconds=float(
                os.environ.get(
                    "AB_PEDAGOGY_SERVICE_TIMEOUT",
                    "30"
                )
            ),
        )

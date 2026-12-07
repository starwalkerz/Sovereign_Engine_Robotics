"""Standard-library HTTP client for an externally served Haystack pipeline.

The recommended deployment target is a Hayhooks OpenAI-compatible
``/v1/chat/completions`` endpoint. This module does not import Haystack and
never starts or manages the external service.
"""

from __future__ import annotations

import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class HaystackServiceError(RuntimeError):
    """Transport, availability, or response failure from Haystack service."""


class HaystackClient:
    """Minimal client for an OpenAI-compatible Haystack service endpoint."""

    def __init__(
        self,
        endpoint_url: str,
        *,
        model: str,
        api_key: str | None = None,
        timeout_seconds: int = 180,
        max_response_bytes: int = 2_000_000,
    ) -> None:
        if not isinstance(endpoint_url, str) or not endpoint_url.startswith(
            ("http://", "https://")
        ):
            raise ValueError("endpoint_url must use HTTP or HTTPS")
        if not isinstance(model, str) or not model.strip():
            raise ValueError("model must be a non-empty string")
        if api_key is not None and (not isinstance(api_key, str) or not api_key):
            raise ValueError("api_key must be a non-empty string when supplied")
        if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, int) or timeout_seconds < 1:
            raise ValueError("timeout_seconds must be a positive integer")
        if isinstance(max_response_bytes, bool) or not isinstance(max_response_bytes, int) or max_response_bytes < 1:
            raise ValueError("max_response_bytes must be a positive integer")

        self._endpoint_url = endpoint_url
        self._model = model
        self._api_key = api_key
        self._timeout = timeout_seconds
        self._max_response_bytes = max_response_bytes

    def chat(self, *, messages: list[dict[str, str]]) -> str:
        payload = {
            "model": self._model,
            "messages": messages,
            "stream": False,
            "response_format": {"type": "json_object"},
        }
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"

        request = Request(
            self._endpoint_url,
            data=json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urlopen(request, timeout=self._timeout) as response:
                raw = response.read(self._max_response_bytes + 1)
        except HTTPError as exc:
            raise HaystackServiceError(
                f"Haystack service returned HTTP status {exc.code}"
            ) from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise HaystackServiceError("Haystack service is unavailable") from exc

        if len(raw) > self._max_response_bytes:
            raise HaystackServiceError("Haystack response exceeds configured size limit")
        try:
            decoded = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise HaystackServiceError("Haystack service returned invalid JSON") from exc

        if not isinstance(decoded, dict):
            raise HaystackServiceError("Haystack response must be a JSON object")
        choices = decoded.get("choices")
        if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
            raise HaystackServiceError("Haystack response has no chat completion choice")
        message = choices[0].get("message")
        if not isinstance(message, dict):
            raise HaystackServiceError("Haystack response has no completion message")
        content: Any = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise HaystackServiceError("Haystack returned empty completion content")
        return content

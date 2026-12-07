"""HTTP-only client for an independently deployed spaCy-backed service.

This package does not import, vendor, install, or execute spaCy.
"""
from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class SpaCyServiceError(RuntimeError):
    """The external NLP service could not provide a valid response."""


DEFAULT_TASKS = (
    "tokenize",
    "sentences",
    "entities",
    "pos",
    "dependencies",
    "lemmatize",
    "textcat",
)


class SpaCyServiceClient:
    """Call a user-deployed JSON HTTP API backed by spaCy.

    The service contract is documented in README.md. The URL is trusted
    deployment configuration, never supplied by an untrusted task payload.
    """

    def __init__(
        self,
        endpoint_url: str,
        *,
        api_key: str | None = None,
        timeout_seconds: int = 30,
        max_response_bytes: int = 2_000_000,
        max_text_characters: int = 100_000,
    ) -> None:
        if not isinstance(endpoint_url, str) or not endpoint_url.startswith(("http://", "https://")):
            raise ValueError("endpoint_url must use HTTP or HTTPS")
        if timeout_seconds < 1 or max_response_bytes < 1 or max_text_characters < 1:
            raise ValueError("limits must be positive")
        self._url = endpoint_url
        self._api_key = api_key
        self._timeout = timeout_seconds
        self._max_response_bytes = max_response_bytes
        self._max_text_characters = max_text_characters

    def analyze(
        self,
        text: str,
        *,
        tasks: Sequence[str] | None = None,
        options: Mapping[str, Any] | None = None,
        request_id: str | None = None,
    ) -> dict[str, Any]:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("text must be a non-empty string")
        if len(text) > self._max_text_characters:
            raise ValueError("text exceeds configured character limit")
        selected = tuple(tasks) if tasks is not None else DEFAULT_TASKS
        if not selected or any(not isinstance(item, str) or not item.strip() for item in selected):
            raise ValueError("tasks must contain non-empty strings")
        if len(set(selected)) != len(selected):
            raise ValueError("tasks must not contain duplicates")
        if options is not None and not isinstance(options, Mapping):
            raise ValueError("options must be a mapping")

        payload: dict[str, Any] = {
            "schema_version": "sovereign-spacy-request-v1",
            "text": text,
            "tasks": list(selected),
            "options": dict(options or {}),
        }
        if request_id is not None:
            if not isinstance(request_id, str) or not request_id.strip():
                raise ValueError("request_id must be a non-empty string")
            payload["request_id"] = request_id

        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        request = Request(
            self._url,
            data=json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urlopen(request, timeout=self._timeout) as response:
                raw = response.read(self._max_response_bytes + 1)
        except HTTPError as exc:
            raise SpaCyServiceError(f"spaCy service returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise SpaCyServiceError("spaCy service is unavailable") from exc

        if len(raw) > self._max_response_bytes:
            raise SpaCyServiceError("spaCy service response exceeds size limit")
        try:
            decoded = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SpaCyServiceError("spaCy service returned invalid JSON") from exc
        if not isinstance(decoded, dict):
            raise SpaCyServiceError("spaCy service response must be a JSON object")
        if decoded.get("schema_version") != "sovereign-spacy-response-v1":
            raise SpaCyServiceError("unsupported or missing spaCy response schema_version")
        if not isinstance(decoded.get("results"), dict):
            raise SpaCyServiceError("spaCy response must contain an object-valued 'results'")
        return decoded

"""HTTP-only adapter for an independently deployed spaCy-transformers service.

This package does not import, vendor, install, or execute spaCy, PyTorch, or
Hugging Face Transformers. It speaks a small versioned JSON service contract.
"""
from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class SpaCyTransformersServiceError(RuntimeError):
    """The external transformer service failed or returned invalid data."""


DEFAULT_OUTPUTS = (
    "tokens",
    "wordpieces",
    "alignment",
    "last_hidden_state",
)


class SpaCyTransformersClient:
    """Call a separately hosted service wrapping a spaCy transformer pipeline.

    The endpoint URL is trusted deployment configuration, never task content.
    The server-side implementation and supported model are deployment-specific.
    """

    def __init__(
        self,
        endpoint_url: str,
        *,
        model: str | None = None,
        api_key: str | None = None,
        timeout_seconds: int = 120,
        max_response_bytes: int = 16_000_000,
        max_text_characters: int = 100_000,
    ) -> None:
        if not isinstance(endpoint_url, str) or not endpoint_url.startswith(("http://", "https://")):
            raise ValueError("endpoint_url must use HTTP or HTTPS")
        if timeout_seconds < 1 or max_response_bytes < 1 or max_text_characters < 1:
            raise ValueError("limits must be positive")
        if model is not None and (not isinstance(model, str) or not model.strip()):
            raise ValueError("model must be a non-empty string when supplied")
        self._url = endpoint_url
        self._model = model
        self._api_key = api_key
        self._timeout = timeout_seconds
        self._max_response_bytes = max_response_bytes
        self._max_text_characters = max_text_characters

    def encode(
        self,
        text: str,
        *,
        outputs: Sequence[str] | None = None,
        options: Mapping[str, Any] | None = None,
        request_id: str | None = None,
    ) -> dict[str, Any]:
        """Request transformer-derived representations for one text input.

        Returned tensors/arrays must be serialized by the remote service into
        JSON-compatible lists or objects. The adapter does not interpret them.
        """
        if not isinstance(text, str) or not text.strip():
            raise ValueError("text must be a non-empty string")
        if len(text) > self._max_text_characters:
            raise ValueError("text exceeds configured character limit")
        selected = tuple(outputs) if outputs is not None else DEFAULT_OUTPUTS
        if not selected or any(not isinstance(item, str) or not item.strip() for item in selected):
            raise ValueError("outputs must contain non-empty strings")
        if len(set(selected)) != len(selected):
            raise ValueError("outputs must not contain duplicates")
        if options is not None and not isinstance(options, Mapping):
            raise ValueError("options must be a mapping")
        if request_id is not None and (not isinstance(request_id, str) or not request_id.strip()):
            raise ValueError("request_id must be a non-empty string")

        payload: dict[str, Any] = {
            "schema_version": "sovereign-spacy-transformers-request-v1",
            "text": text,
            "outputs": list(selected),
            "options": dict(options or {}),
        }
        if self._model is not None:
            payload["model"] = self._model
        if request_id is not None:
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
            raise SpaCyTransformersServiceError(
                f"spaCy-transformers service returned HTTP {exc.code}"
            ) from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise SpaCyTransformersServiceError(
                "spaCy-transformers service is unavailable"
            ) from exc
        if len(raw) > self._max_response_bytes:
            raise SpaCyTransformersServiceError("service response exceeds configured size limit")
        try:
            decoded = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SpaCyTransformersServiceError("service returned invalid JSON") from exc
        if not isinstance(decoded, dict):
            raise SpaCyTransformersServiceError("service response must be a JSON object")
        if decoded.get("schema_version") != "sovereign-spacy-transformers-response-v1":
            raise SpaCyTransformersServiceError("unsupported or missing response schema_version")
        if not isinstance(decoded.get("outputs"), dict):
            raise SpaCyTransformersServiceError("response must contain an object-valued 'outputs'")
        return decoded

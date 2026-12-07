"""Standard-library client for a separately deployed prime-rl inference router.

prime-rl's documented inference deployment fronts vLLM engines with a single
client-facing router. This adapter uses the OpenAI-compatible chat-completions
and models endpoints exposed by that inference service. It does not manage RL
training jobs or import prime-rl/vLLM.
"""
from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen


class PrimeRLServiceError(RuntimeError):
    """An HTTP, transport, or response-contract error from the remote service."""


class PrimeRLClient:
    """Call a remote prime-rl inference router using its OpenAI-compatible API."""

    def __init__(
        self,
        base_url: str,
        *,
        model: str,
        api_key: str | None = None,
        timeout_seconds: int = 120,
        max_response_bytes: int = 8_000_000,
    ) -> None:
        if not isinstance(base_url, str) or not base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must be an HTTP(S) URL")
        if not isinstance(model, str) or not model.strip():
            raise ValueError("model must be non-empty")
        if timeout_seconds < 1 or max_response_bytes < 1:
            raise ValueError("limits must be positive")
        self._base_url = base_url.rstrip("/") + "/"
        self._model = model
        self._api_key = api_key
        self._timeout = timeout_seconds
        self._max_response_bytes = max_response_bytes

    def chat_completions(
        self,
        messages: Sequence[Mapping[str, Any]],
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
        top_p: float | None = None,
        stop: str | Sequence[str] | None = None,
        extra_body: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Submit a chat-completions request and return the decoded response.

        ``extra_body`` is passed through for server/model-specific vLLM options.
        Callers should only provide options supported by their deployed server.
        """
        if not messages:
            raise ValueError("messages must not be empty")
        normalized: list[dict[str, Any]] = []
        for message in messages:
            if not isinstance(message, Mapping):
                raise ValueError("each message must be a mapping")
            role = message.get("role")
            if not isinstance(role, str) or not role.strip():
                raise ValueError("each message requires a non-empty role")
            if "content" not in message:
                raise ValueError("each message requires content")
            normalized.append(dict(message))
        if temperature is not None and not 0 <= temperature <= 2:
            raise ValueError("temperature must be between 0 and 2")
        if top_p is not None and not 0 < top_p <= 1:
            raise ValueError("top_p must be in (0, 1]")
        if max_tokens is not None and max_tokens < 1:
            raise ValueError("max_tokens must be positive")
        if extra_body is not None and not isinstance(extra_body, Mapping):
            raise ValueError("extra_body must be a mapping")

        payload: dict[str, Any] = {"model": self._model, "messages": normalized, "stream": False}
        if temperature is not None:
            payload["temperature"] = temperature
        if top_p is not None:
            payload["top_p"] = top_p
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        if stop is not None:
            payload["stop"] = stop
        if extra_body:
            overlap = payload.keys() & extra_body.keys()
            if overlap:
                raise ValueError(f"extra_body cannot override reserved fields: {sorted(overlap)}")
            payload.update(dict(extra_body))

        response = self._post("v1/chat/completions", payload)
        choices = response.get("choices")
        if not isinstance(choices, list) or not choices:
            raise PrimeRLServiceError("response is missing completion choices")
        first = choices[0]
        if not isinstance(first, dict) or not isinstance(first.get("message"), dict):
            raise PrimeRLServiceError("response contains an invalid completion choice")
        return response

    def list_models(self) -> dict[str, Any]:
        """Return the model catalogue exposed by the inference router."""
        return self._get("v1/models")

    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        return headers

    def _post(self, path: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        request = Request(
            urljoin(self._base_url, path),
            data=json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8"),
            headers=self._headers(),
            method="POST",
        )
        return self._send(request)

    def _get(self, path: str) -> dict[str, Any]:
        request = Request(urljoin(self._base_url, path), headers=self._headers(), method="GET")
        return self._send(request)

    def _send(self, request: Request) -> dict[str, Any]:
        try:
            with urlopen(request, timeout=self._timeout) as response:
                raw = response.read(self._max_response_bytes + 1)
        except HTTPError as exc:
            raise PrimeRLServiceError(f"inference service returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise PrimeRLServiceError("prime-rl inference service is unavailable") from exc
        if len(raw) > self._max_response_bytes:
            raise PrimeRLServiceError("response exceeds configured size limit")
        try:
            decoded = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise PrimeRLServiceError("inference service returned invalid JSON") from exc
        if not isinstance(decoded, dict):
            raise PrimeRLServiceError("inference service response must be a JSON object")
        return decoded

"""Standard-library HTTP adapter for an independently deployed n8n service.

Workflow invocation uses explicitly configured n8n production webhooks. The
public REST API is used only for workflow discovery and execution inspection;
no private /rest endpoints or assumed execution-start API are used.
"""
from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from .errors import N8nServiceError
from .models import WorkflowRegistry, require_mapping


class N8nClient:
    """Call a separately hosted n8n instance through its public interfaces."""

    def __init__(
        self,
        api_base_url: str,
        api_key: str,
        *,
        webhook_base_url: str | None = None,
        registry: WorkflowRegistry | None = None,
        timeout_seconds: int = 30,
        max_response_bytes: int = 8_000_000,
    ) -> None:
        self._api_base = self._normalize_base(api_base_url, "api_base_url")
        self._webhook_base = self._normalize_base(
            webhook_base_url or self._origin(self._api_base), "webhook_base_url"
        )
        if not isinstance(api_key, str) or not api_key.strip():
            raise ValueError("api_key must be non-empty")
        if timeout_seconds < 1 or max_response_bytes < 1:
            raise ValueError("timeout and response limits must be positive")
        self._api_key = api_key
        self._registry = registry or WorkflowRegistry()
        self._timeout = timeout_seconds
        self._max_response_bytes = max_response_bytes

    @staticmethod
    def _normalize_base(value: str, label: str) -> str:
        if not isinstance(value, str):
            raise ValueError(f"{label} must be an HTTP(S) URL")
        parsed = urlsplit(value.strip())
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError(f"{label} must be an absolute HTTP(S) URL")
        if parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError(f"{label} must not contain credentials, query, or fragment")
        return value.strip().rstrip("/")

    @staticmethod
    def _origin(url: str) -> str:
        parsed = urlsplit(url)
        return urlunsplit((parsed.scheme, parsed.netloc, "", "", ""))

    def list_workflows(self, *, active: bool | None = None, limit: int = 100,
                       cursor: str | None = None) -> dict[str, Any]:
        """List workflows through n8n's public REST API (one page)."""
        if not 1 <= limit <= 250:
            raise ValueError("limit must be between 1 and 250")
        params: dict[str, str] = {"limit": str(limit)}
        if active is not None:
            params["active"] = str(active).lower()
        if cursor:
            params["cursor"] = cursor
        return self._api_get("workflows", params=params)

    def get_workflow(self, workflow_id: str) -> dict[str, Any]:
        """Retrieve workflow metadata; this does not authorize its execution."""
        return self._api_get(f"workflows/{quote(self._validate_id(workflow_id), safe='')}")

    def execute_workflow(
        self,
        workflow_id: str,
        payload: Mapping[str, Any],
        *,
        idempotency_key: str | None = None,
    ) -> Any:
        """Low-level invocation of an allowlisted production webhook.

        This method is a transport primitive, not an authorization boundary.
        Production Sovereign integrations should expose it only inside the
        one-shot ``sovereign_n8n.worker`` process, invoked by the generic
        Sovereign external-process bridge after normal dispatch authorization.
        Never hand this client or its credentials to a model or untrusted plugin.

        n8n must have a Webhook trigger configured for the contract's path and
        published/active as appropriate. The workflow controls its own response
        mode; this method returns the decoded JSON response it actually sends.
        """
        contract = self._registry.get(self._validate_id(workflow_id))
        body = require_mapping(payload, "payload")
        missing = [key for key in contract.required_input_fields if key not in body]
        if missing:
            raise ValueError(f"payload is missing required fields: {', '.join(missing)}")
        encoded = json.dumps(dict(body), ensure_ascii=False, allow_nan=False).encode("utf-8")
        if len(encoded) > contract.max_payload_bytes:
            raise ValueError("payload exceeds workflow contract size limit")
        headers = self._headers(json_body=True)
        if idempotency_key is not None:
            if not isinstance(idempotency_key, str) or not idempotency_key.strip():
                raise ValueError("idempotency_key must be a non-empty string")
            if len(idempotency_key) > 200 or any(ord(ch) < 33 or ord(ch) > 126 for ch in idempotency_key):
                raise ValueError("idempotency_key must contain 1-200 printable ASCII characters")
            headers["Idempotency-Key"] = idempotency_key
        url = self._webhook_url(contract.webhook_path)
        request = Request(url, data=encoded, headers=headers, method="POST")
        result = self._send(request, allow_empty=False)
        if contract.required_output_fields:
            if not isinstance(result, Mapping):
                raise N8nServiceError("workflow response must be a JSON object")
            missing_output = [key for key in contract.required_output_fields if key not in result]
            if missing_output:
                raise N8nServiceError(
                    "workflow response is missing required fields: " + ", ".join(missing_output)
                )
        return result

    def list_executions(
        self, *, workflow_id: str | None = None, status: str | None = None,
        limit: int = 100, cursor: str | None = None,
    ) -> dict[str, Any]:
        """List execution records using the public API."""
        if not 1 <= limit <= 250:
            raise ValueError("limit must be between 1 and 250")
        params: dict[str, str] = {"limit": str(limit)}
        if workflow_id is not None:
            params["workflowId"] = self._validate_id(workflow_id)
        if status is not None:
            if not isinstance(status, str) or not status.strip() or len(status) > 40:
                raise ValueError("status must be a non-empty string of at most 40 characters")
            params["status"] = status
        if cursor:
            params["cursor"] = cursor
        return self._api_get("executions", params=params)

    def get_execution(self, execution_id: str, *, include_data: bool = False) -> dict[str, Any]:
        """Retrieve an execution record by its n8n execution ID."""
        params = {"includeData": str(include_data).lower()}
        return self._api_get(
            f"executions/{quote(self._validate_id(execution_id), safe='')}", params=params
        )

    @staticmethod
    def _validate_id(value: str) -> str:
        if not isinstance(value, str) or not value.strip() or len(value) > 200:
            raise ValueError("identifier must be a non-empty string of at most 200 characters")
        if any(ord(ch) < 33 or ord(ch) > 126 for ch in value):
            raise ValueError("identifier must contain printable ASCII without spaces")
        return value

    def _webhook_url(self, path: str) -> str:
        if not isinstance(path, str) or not path or path.startswith(("/", "//")):
            raise ValueError("workflow webhook path must be a relative URL path")
        if "?" in path or "#" in path or "\\" in path or any(p == ".." for p in path.split("/")):
            raise ValueError("workflow webhook path contains unsafe URL components")
        url = self._webhook_base + "/" + path.lstrip("/")
        if self._origin(url) != self._origin(self._webhook_base):
            raise ValueError("workflow webhook URL must remain on the configured service origin")
        return url

    def _api_get(self, path: str, *, params: Mapping[str, str] | None = None) -> dict[str, Any]:
        url = self._api_base + "/" + path.lstrip("/")
        if params:
            url += "?" + urlencode(params)
        return self._send(Request(url, headers=self._headers(), method="GET"))

    def _headers(self, *, json_body: bool = False) -> dict[str, str]:
        headers = {"Accept": "application/json", "X-N8N-API-KEY": self._api_key}
        if json_body:
            headers["Content-Type"] = "application/json"
        return headers

    def _send(self, request: Request, *, allow_empty: bool = True) -> Any:
        try:
            with urlopen(request, timeout=self._timeout) as response:
                raw = response.read(self._max_response_bytes + 1)
        except HTTPError as exc:
            raise N8nServiceError(f"n8n service returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise N8nServiceError("n8n service is unavailable") from exc
        if len(raw) > self._max_response_bytes:
            raise N8nServiceError("n8n response exceeds configured size limit")
        if not raw:
            if allow_empty:
                return {}
            raise N8nServiceError("n8n webhook returned an empty response")
        try:
            return json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise N8nServiceError("n8n service returned invalid JSON") from exc

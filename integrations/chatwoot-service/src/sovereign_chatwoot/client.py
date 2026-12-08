"""Small Chatwoot public-API client; no Chatwoot code or SDK is bundled."""
from __future__ import annotations
import json
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from typing import Any, Mapping
from .config import ChatwootConfig

class ChatwootError(RuntimeError):
    """Chatwoot transport, API or response error."""

class ChatwootClient:
    def __init__(self, config: ChatwootConfig):
        self.config = config
        self._base = config.base_url.rstrip("/")

    def list_conversations(self, *, status: str | None = None, page: int = 1) -> Any:
        params = {"page": str(self._positive_int(page, "page"))}
        if status is not None:
            if status not in {"open", "resolved", "pending", "snoozed", "all"}:
                raise ValueError("unsupported conversation status")
            params["status"] = status
        return self._request("GET", self._account_path("conversations") + "?" + urlencode(params))

    def get_conversation(self, conversation_id: str) -> Any:
        return self._request("GET", self._account_path("conversations") + "/" + self._id(conversation_id))

    def create_message(self, conversation_id: str, content: str, *, private: bool = False) -> Any:
        if not isinstance(content, str) or not content.strip() or len(content) > 20000:
            raise ValueError("content must contain 1..20000 characters")
        if not isinstance(private, bool):
            raise ValueError("private must be boolean")
        body = {"content": content, "message_type": "outgoing", "private": private}
        return self._request("POST", self._account_path("conversations") + "/" + self._id(conversation_id) + "/messages", body)

    def list_inboxes(self) -> Any:
        return self._request("GET", self._account_path("inboxes"))

    def search_contacts(self, query: str) -> Any:
        if not isinstance(query, str) or not query.strip() or len(query) > 300:
            raise ValueError("query must contain 1..300 characters")
        return self._request("GET", self._account_path("contacts/search") + "?" + urlencode({"q": query}))

    def _account_path(self, suffix: str) -> str:
        return "/api/v1/accounts/" + self.config.account_id + "/" + suffix

    @staticmethod
    def _id(value: str) -> str:
        if not isinstance(value, str) or not value.isdigit() or len(value) > 20:
            raise ValueError("Chatwoot resource ID must be numeric")
        return quote(value, safe="")

    @staticmethod
    def _positive_int(value: int, name: str) -> int:
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer")
        return value

    def _request(self, method: str, path: str, body: Mapping[str, Any] | None = None) -> Any:
        data = None if body is None else json.dumps(body, ensure_ascii=False, allow_nan=False).encode("utf-8")
        headers = {"Accept": "application/json", "api_access_token": self.config.api_token}
        if data is not None:
            headers["Content-Type"] = "application/json"
        request = Request(self._base + path, data=data, headers=headers, method=method)
        try:
            with urlopen(request, timeout=self.config.timeout_seconds) as response:
                raw = response.read(self.config.max_response_bytes + 1)
        except HTTPError as exc:
            raise ChatwootError(f"Chatwoot returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise ChatwootError("Chatwoot service is unavailable") from exc
        if len(raw) > self.config.max_response_bytes:
            raise ChatwootError("Chatwoot response exceeds configured size limit")
        if not raw:
            return {}
        try:
            result = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ChatwootError("Chatwoot returned invalid JSON") from exc
        if not isinstance(result, (dict, list)):
            raise ChatwootError("Chatwoot response must be a JSON object or array")
        return result

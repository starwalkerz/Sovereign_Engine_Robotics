"""One-shot worker implementing the existing Sovereign process-bridge envelope."""
from __future__ import annotations
import json, os, sys
from typing import Any, Mapping
from .client import ChatwootClient
from .config import ChatwootConfig

class ChatwootRequestError(ValueError): pass

def _registry() -> dict[str, dict[str, Any]]:
    raw = os.environ.get("SOVEREIGN_CHATWOOT_ACTIONS_JSON", "")
    if not raw: raise ChatwootRequestError("operator action allowlist is not configured")
    try: items = json.loads(raw)
    except json.JSONDecodeError as exc: raise ChatwootRequestError("action allowlist is invalid JSON") from exc
    if not isinstance(items, list): raise ChatwootRequestError("action allowlist must be a JSON array")
    result = {}
    for item in items:
        if not isinstance(item, dict) or set(item) - {"action_type", "operation", "required_fields"}:
            raise ChatwootRequestError("action allowlist entry has unexpected fields")
        action, operation = item.get("action_type"), item.get("operation")
        if not isinstance(action, str) or not action.strip() or action in result:
            raise ChatwootRequestError("action types must be unique non-empty strings")
        if operation not in {"list_conversations", "get_conversation", "create_message", "list_inboxes", "search_contacts"}:
            raise ChatwootRequestError("unsupported Chatwoot operation in operator allowlist")
        required = item.get("required_fields", [])
        if not isinstance(required, list) or any(not isinstance(x, str) or not x for x in required):
            raise ChatwootRequestError("required_fields must be an array of non-empty strings")
        result[action] = {"operation": operation, "required_fields": tuple(required)}
    return result

def handle(request: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(request, Mapping) or set(request) != {"protocol_version", "request_id", "action_type", "payload", "context"}:
        raise ChatwootRequestError("bridge request has unexpected fields")
    if request["protocol_version"] != 1: raise ChatwootRequestError("unsupported bridge protocol version")
    rid, action, payload, context = request["request_id"], request["action_type"], request["payload"], request["context"]
    if not isinstance(rid, str) or not rid or not isinstance(action, str): raise ChatwootRequestError("request correlation and action type are required")
    if not isinstance(payload, dict) or not isinstance(context, dict): raise ChatwootRequestError("payload and context must be JSON objects")
    if set(context) != {"execution_id", "task_id", "plan_id", "action_ordinal", "idempotency_key"} or not context.get("idempotency_key"):
        raise ChatwootRequestError("complete Sovereign dispatch context and idempotency key are required")
    contract = _registry().get(action)
    if contract is None: raise ChatwootRequestError("action type is not allowlisted")
    allowed = {
        "list_conversations": {"status", "page"}, "get_conversation": {"conversation_id"},
        "create_message": {"conversation_id", "content", "private"},
        "list_inboxes": set(), "search_contacts": {"query"},
    }[contract["operation"]]
    if set(payload) - allowed: raise ChatwootRequestError("payload contains fields not supported by this operation")
    missing = set(contract["required_fields"]) - set(payload)
    if missing: raise ChatwootRequestError("payload is missing required fields")
    client = ChatwootClient(ChatwootConfig.from_env())
    op = contract["operation"]
    if op == "list_conversations": output = client.list_conversations(status=payload.get("status"), page=payload.get("page", 1))
    elif op == "get_conversation": output = client.get_conversation(payload["conversation_id"])
    elif op == "create_message": output = client.create_message(payload["conversation_id"], payload["content"], private=payload.get("private", False))
    elif op == "list_inboxes": output = client.list_inboxes()
    else: output = client.search_contacts(payload["query"])
    # The returned service data is untrusted. It is not a permission or a dispatch instruction.
    return {"protocol_version": 1, "request_id": rid, "success": True, "output": {"service": "chatwoot", "operation": op, "data": output, "untrusted": True}}

def main() -> int:
    try:
        raw = sys.stdin.buffer.read(1_000_001)
        if len(raw) > 1_000_000: raise ChatwootRequestError("request exceeds worker limit")
        request = json.loads(raw.decode("utf-8"))
        response = handle(request)
        sys.stdout.write(json.dumps(response, ensure_ascii=False, allow_nan=False, separators=(",", ":")))
        return 0
    except Exception as exc:
        rid = "unknown"
        try:
            if isinstance(locals().get("request"), dict): rid = request.get("request_id", "unknown")
        except Exception: pass
        response = {"protocol_version": 1, "request_id": rid if isinstance(rid, str) else "unknown", "success": False, "error_code": "CHATWOOT_WORKER_REJECTED", "error_message": str(exc)[:500]}
        sys.stdout.write(json.dumps(response, ensure_ascii=False, allow_nan=False, separators=(",", ":")))
        return 0

if __name__ == "__main__": raise SystemExit(main())

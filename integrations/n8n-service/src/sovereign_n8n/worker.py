"""One-shot JSON worker for invocation through Sovereign's process bridge.

Workflow routing is fixed by operator environment configuration. A request may
select an action_type but cannot supply or override a workflow ID or webhook URL.
"""
from __future__ import annotations

import json
import os
import sys
from collections.abc import Mapping
from typing import Any

from .config import N8nConfig
from .errors import N8nServiceError, N8nWorkflowNotAllowed
from .models import WorkflowContract, WorkflowRegistry

PROTOCOL_VERSION = 1
MAX_REQUEST_BYTES = 1_000_000


def _registry_from_env() -> tuple[WorkflowRegistry, dict[str, str]]:
    raw = os.environ.get("SOVEREIGN_N8N_WORKFLOWS_JSON", "")
    if not raw:
        raise ValueError("SOVEREIGN_N8N_WORKFLOWS_JSON is required")
    try:
        rows = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("SOVEREIGN_N8N_WORKFLOWS_JSON must be valid JSON") from exc
    if not isinstance(rows, list) or not rows:
        raise ValueError("workflow configuration must be a non-empty JSON array")
    contracts: list[WorkflowContract] = []
    action_map: dict[str, str] = {}
    for row in rows:
        if not isinstance(row, Mapping):
            raise ValueError("workflow configuration entries must be objects")
        action_type = row.get("action_type")
        workflow_id = row.get("workflow_id")
        if not isinstance(action_type, str) or not action_type.strip():
            raise ValueError("each workflow requires a non-empty action_type")
        if action_type in action_map:
            raise ValueError("workflow action_type values must be unique")
        if not isinstance(workflow_id, str) or not workflow_id.strip():
            raise ValueError("each workflow requires a non-empty workflow_id")
        contract = WorkflowContract(
            workflow_id=workflow_id,
            webhook_path=row.get("webhook_path", ""),
            required_input_fields=tuple(row.get("required_input_fields", ())),
            required_output_fields=tuple(row.get("required_output_fields", ())),
            max_payload_bytes=row.get("max_payload_bytes", 1_000_000),
        )
        contracts.append(contract)
        action_map[action_type] = workflow_id
    registry = WorkflowRegistry.from_contracts(contracts)
    return registry, action_map


def handle(request: Any) -> dict[str, Any]:
    if not isinstance(request, Mapping):
        raise ValueError("worker request must be a JSON object")
    if set(request) != {"protocol_version", "request_id", "action_type", "payload", "context"}:
        raise ValueError("worker request contains missing or unexpected fields")
    if request.get("protocol_version") != PROTOCOL_VERSION:
        raise ValueError("unsupported protocol version")
    request_id = request.get("request_id")
    action_type = request.get("action_type")
    payload = request.get("payload")
    context = request.get("context")
    if not isinstance(request_id, str) or not request_id:
        raise ValueError("request_id is required")
    if not isinstance(action_type, str) or not action_type:
        raise ValueError("action_type is required")
    if not isinstance(payload, Mapping):
        raise ValueError("payload must be a JSON object")
    if not isinstance(context, Mapping):
        raise ValueError("context must be a JSON object")
    context_fields = {"execution_id", "task_id", "plan_id", "action_ordinal", "idempotency_key"}
    if set(context) != context_fields:
        raise ValueError("context contains missing or unexpected fields")
    for key in ("execution_id", "task_id", "plan_id", "idempotency_key"):
        if not isinstance(context.get(key), str) or not context[key]:
            raise ValueError(f"context field {key} must be non-empty text")
    ordinal = context.get("action_ordinal")
    if isinstance(ordinal, bool) or not isinstance(ordinal, int) or ordinal < 0:
        raise ValueError("context action_ordinal must be a non-negative integer")

    registry, action_map = _registry_from_env()
    workflow_id = action_map.get(action_type)
    if workflow_id is None:
        raise N8nWorkflowNotAllowed("action type is not configured for n8n")
    # The model/request cannot provide workflow_id, webhook_path or API credentials.
    idempotency_key = context.get("idempotency_key")
    if not isinstance(idempotency_key, str) or not idempotency_key:
        raise ValueError("Sovereign dispatch idempotency key is required")
    client = N8nConfig.from_env().create_client(registry=registry)
    output = client.execute_workflow(
        workflow_id,
        payload,
        idempotency_key=idempotency_key,
    )
    return {
        "protocol_version": PROTOCOL_VERSION,
        "request_id": request_id,
        "success": True,
        "output": output,
    }


def main() -> int:
    raw = sys.stdin.buffer.read(MAX_REQUEST_BYTES + 1)
    request_id = "unknown"
    try:
        if len(raw) > MAX_REQUEST_BYTES:
            raise ValueError("worker request exceeds size limit")
        request = json.loads(raw.decode("utf-8"))
        if isinstance(request, Mapping) and isinstance(request.get("request_id"), str):
            request_id = request["request_id"]
        response = handle(request)
    except N8nWorkflowNotAllowed:
        response = {
            "protocol_version": PROTOCOL_VERSION,
            "request_id": request_id,
            "success": False,
            "error_code": "N8N_ACTION_NOT_ALLOWED",
            "error_message": "The action type is not allowlisted by the operator.",
        }
    except (N8nServiceError, OSError, TimeoutError):
        response = {
            "protocol_version": PROTOCOL_VERSION,
            "request_id": request_id,
            "success": False,
            "error_code": "N8N_SERVICE_FAILURE",
            "error_message": "The configured n8n workflow could not be completed.",
        }
    except Exception:
        response = {
            "protocol_version": PROTOCOL_VERSION,
            "request_id": request_id,
            "success": False,
            "error_code": "N8N_WORKER_REJECTED",
            "error_message": "The n8n worker rejected an invalid or incomplete request.",
        }
    sys.stdout.write(json.dumps(response, ensure_ascii=False, allow_nan=False) + "\n")
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

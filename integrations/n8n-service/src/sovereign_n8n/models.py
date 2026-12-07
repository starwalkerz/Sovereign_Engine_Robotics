"""Small immutable data contracts for external n8n workflows."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping


@dataclass(frozen=True, slots=True)
class WorkflowContract:
    """Allowlisted workflow and its externally reachable production webhook.

    ``webhook_path`` is a path relative to the configured webhook base URL,
    for example ``webhook/customer-intake``. It is never accepted from an LLM
    or from an untrusted workflow-discovery response.
    """

    workflow_id: str
    webhook_path: str
    required_input_fields: tuple[str, ...] = ()
    required_output_fields: tuple[str, ...] = ()
    max_payload_bytes: int = 1_000_000

    def __post_init__(self) -> None:
        if not self.workflow_id or not self.workflow_id.strip():
            raise ValueError("workflow_id must be non-empty")
        if not self.webhook_path or not self.webhook_path.strip():
            raise ValueError("webhook_path must be non-empty")
        if self.webhook_path.startswith(("http://", "https://", "//")):
            raise ValueError("webhook_path must be a relative path, not a URL")
        if "?" in self.webhook_path or "#" in self.webhook_path:
            raise ValueError("webhook_path must not contain a query or fragment")
        if any(part == ".." for part in self.webhook_path.split("/")):
            raise ValueError("webhook_path must not contain parent traversal")
        if self.max_payload_bytes < 1:
            raise ValueError("max_payload_bytes must be positive")


@dataclass(frozen=True, slots=True)
class WorkflowRegistry:
    """Explicit set of workflows Sovereign is permitted to invoke."""

    contracts: Mapping[str, WorkflowContract] = field(default_factory=dict)

    def get(self, workflow_id: str) -> WorkflowContract:
        try:
            contract = self.contracts[workflow_id]
        except KeyError as exc:
            from .errors import N8nWorkflowNotAllowed
            raise N8nWorkflowNotAllowed(
                f"workflow {workflow_id!r} is not allowlisted"
            ) from exc
        if contract.workflow_id != workflow_id:
            raise ValueError("workflow registry key does not match contract workflow_id")
        return contract

    @classmethod
    def from_contracts(cls, contracts: tuple[WorkflowContract, ...] | list[WorkflowContract]) -> "WorkflowRegistry":
        indexed = {item.workflow_id: item for item in contracts}
        if len(indexed) != len(contracts):
            raise ValueError("workflow contract IDs must be unique")
        return cls(contracts=indexed)


def require_mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} must be a mapping")
    return value

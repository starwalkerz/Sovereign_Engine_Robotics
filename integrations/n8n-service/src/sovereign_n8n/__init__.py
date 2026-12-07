"""Optional MIT-licensed adapter for an independently deployed n8n service."""
from .client import N8nClient
from .config import N8nConfig
from .errors import N8nConfigurationError, N8nServiceError, N8nWorkflowNotAllowed
from .models import WorkflowContract, WorkflowRegistry

__all__ = [
    "N8nClient",
    "N8nConfig",
    "N8nConfigurationError",
    "N8nServiceError",
    "N8nWorkflowNotAllowed",
    "WorkflowContract",
    "WorkflowRegistry",
]

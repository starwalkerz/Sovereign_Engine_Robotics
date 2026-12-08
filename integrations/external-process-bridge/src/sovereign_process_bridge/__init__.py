"""Optional process-isolated action bridge for Sovereign integrations."""
from .contracts import PROTOCOL_VERSION, ProcessSpec
from .handler import ProcessActionHandler, ProcessIntegrationAdapter

__all__ = [
    "PROTOCOL_VERSION",
    "ProcessActionHandler",
    "ProcessIntegrationAdapter",
    "ProcessSpec",
]

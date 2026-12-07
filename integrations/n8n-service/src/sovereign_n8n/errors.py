"""Errors raised by the optional external n8n service adapter."""


class N8nServiceError(RuntimeError):
    """HTTP, transport, or response-contract failure from an n8n service."""


class N8nConfigurationError(ValueError):
    """Invalid adapter configuration or workflow contract."""


class N8nWorkflowNotAllowed(N8nConfigurationError):
    """A workflow has not been explicitly allowlisted for invocation."""

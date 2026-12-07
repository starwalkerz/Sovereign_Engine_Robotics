"""Optional HTTP adapter for an external spaCy-backed NLP service."""
from .client import DEFAULT_TASKS, SpaCyServiceClient, SpaCyServiceError
from .config import SpaCyServiceConfig

__all__ = ["DEFAULT_TASKS", "SpaCyServiceClient", "SpaCyServiceError", "SpaCyServiceConfig"]

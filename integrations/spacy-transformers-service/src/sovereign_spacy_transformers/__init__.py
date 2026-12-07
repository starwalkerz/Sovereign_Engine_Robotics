"""Optional HTTP adapter for an external spaCy-transformers service."""
from .client import (
    DEFAULT_OUTPUTS,
    SpaCyTransformersClient,
    SpaCyTransformersServiceError,
)
from .config import SpaCyTransformersConfig

__all__ = [
    "DEFAULT_OUTPUTS",
    "SpaCyTransformersClient",
    "SpaCyTransformersConfig",
    "SpaCyTransformersServiceError",
]

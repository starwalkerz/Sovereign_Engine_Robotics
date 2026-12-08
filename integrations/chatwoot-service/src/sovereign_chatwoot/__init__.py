"""Optional standard-library Chatwoot service adapter."""
from .client import ChatwootClient, ChatwootError
from .config import ChatwootConfig

__all__ = ["ChatwootClient", "ChatwootConfig", "ChatwootError"]

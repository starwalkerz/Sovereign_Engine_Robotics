"""Generic optional settlement coordinator; no chain-specific dependencies."""
from __future__ import annotations
from .contracts import SettlementConfig, StirpesRecord

class SettlementCoordinator:
    def __init__(self, config=None, backend=None):
        self.config = config or SettlementConfig()
        self.backend = backend
        if self.config.enabled and backend is None:
            raise ValueError("enabled settlement requires an injected backend")

    def settle(self, record: StirpesRecord):
        if not self.config.enabled:
            return {"status": "disabled", "network": self.config.network}
        result = self.backend.settle(record)
        return {"status": "submitted", "network": self.config.network, "backend": self.config.backend,
                "result": dict(result)}

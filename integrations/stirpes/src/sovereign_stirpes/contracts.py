"""Transport-neutral public contracts. This module imports no upstream package."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Mapping, Protocol

VERDICT_CODES = frozenset({
    "VERDICT_PASS",
    "VERDICT_REJECTED",
    "VERDICT_CONVERGENCE_BOUND",
    "VERDICT_SAFETY_VETO",
    "VERDICT_PROVIDER_UNAVAILABLE",
})

@dataclass(frozen=True)
class Fingerprint:
    ranking: tuple[str, ...] = ()
    survivor_set: tuple[str, ...] = ()
    topology: tuple[tuple[str, str], ...] = ()
    topology_type: str = "unspecified"
    convergence_depth: int = 0
    capacity: float | None = None
    confidence_bounds: tuple[tuple[str, float], ...] = ()
    composite_scores: tuple[tuple[str, float], ...] = ()
    entropy_bits: tuple[float, float] = (0.0, 0.0)
    modules: tuple[tuple[str, str, float, str], ...] = ()
    verdict_codes: tuple[str, ...] = ()
    metadata: tuple[tuple[str, str], ...] = ()

@dataclass(frozen=True)
class StirpesRecord:
    record_id: str
    session_id: str
    class_hash: str
    clade_hash: str
    fingerprint: Fingerprint
    created_at: str
    payload: Mapping[str, Any] = field(default_factory=dict)

class SettlementBackend(Protocol):
    def settle(self, record: StirpesRecord) -> Mapping[str, Any]: ...

class PayloadCipher(Protocol):
    def encrypt(self, plaintext: bytes, associated_data: bytes = b"") -> bytes: ...
    def decrypt(self, ciphertext: bytes, associated_data: bytes = b"") -> bytes: ...

@dataclass(frozen=True)
class SettlementConfig:
    enabled: bool = False
    network: str = "tezos-etherlink"
    backend: str = "none"

    def __post_init__(self):
        if not self.network.strip():
            raise ValueError("network must be a non-empty identifier")
        if self.enabled and self.backend == "none":
            raise ValueError("enabled settlement requires an explicitly selected backend")

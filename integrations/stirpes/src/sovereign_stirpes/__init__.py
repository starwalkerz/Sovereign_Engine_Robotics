"""Optional downstream observer for completed Sovereign Engine artifacts."""
from .contracts import Fingerprint, StirpesRecord, SettlementConfig, SettlementBackend, PayloadCipher, VERDICT_CODES
from .fingerprint import fingerprint_from_mapping, canonical_form, class_hash
from .adapters import (
    reasoning_result_fingerprint, causal_poset_fingerprint, transformer_output_fingerprint,
    execution_verdict_fingerprint, mapping_artifact,
    reasoning_artifact, causal_poset_artifact, transformer_artifact, execution_verdict_artifact,
)
from .recorder import StirpesRecorder, MAX_LEAF_SET_SIZE
from .clade import clade_hash, clade_census
from .distance import (
    moduli_distance, interleave_distance, wl_distance, wasserstein_1, four_point_condition,
)
from .tree import upgma, neighbor_joining
from .store import (
    AbstractSettlementStore, InMemorySettlementStore, JSONLSettlementStore, HMACCTRCipher,
)
from .settlement import SettlementCoordinator
from .reveal import RevealGate
from .query import records_from_jsonl, clade_transitions
from .lens import StirpesLens
from .signal import shannon_entropy, normalized_jsd, regime_shift

__all__ = [name for name in globals() if not name.startswith("_")]
__version__ = "0.1.0"

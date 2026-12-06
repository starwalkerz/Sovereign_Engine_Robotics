
"""Causality Engine: domain-independent causal-set analysis."""

from .events import CausalEvent
from .relations import (
    CausalRelation,
    RelationType,
    EpistemicStatus,
)
from .poset import CausalPoset
from .intervals import CausalInterval, interval
from .measures import (
    counting_measure,
    weighted_measure,
    local_density,
    causal_fraction,
)
from .geometry import profile, structural_asymmetry
from .horizons import HorizonDetector
from .attractors import CausalAttractor
from .bottlenecks import BottleneckScanner
from .clusters import causal_clusters
from .regimes import analyse_regimes
from .discovery import CausalDiscovery
from .validation import validate_relation
from .provenance import EvidenceRecord, ProvenanceLedger

__version__ = "0.1.0"

__all__ = [
    "CausalEvent",
    "CausalRelation",
    "RelationType",
    "EpistemicStatus",
    "CausalPoset",
    "CausalInterval",
    "interval",
    "counting_measure",
    "weighted_measure",
    "local_density",
    "causal_fraction",
    "profile",
    "structural_asymmetry",
    "HorizonDetector",
    "CausalAttractor",
    "BottleneckScanner",
    "causal_clusters",
    "analyse_regimes",
    "CausalDiscovery",
    "validate_relation",
    "EvidenceRecord",
    "ProvenanceLedger",
]

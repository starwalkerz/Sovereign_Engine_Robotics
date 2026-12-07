"""Information-theoretic public metrics."""
from __future__ import annotations
import math
from collections import Counter

def shannon_entropy(counts):
    values = list(counts.values()) if hasattr(counts, "values") else list(counts)
    total = sum(values)
    if total <= 0:
        return 0.0
    return -sum((value / total) * math.log2(value / total) for value in values if value > 0)

def _distribution(values):
    counts = Counter(values)
    total = sum(counts.values())
    return {key: value / total for key, value in counts.items()} if total else {}

def normalized_jsd(recent, baseline):
    """JSD in bits normalized by log2(2), so its range is [0, 1]."""
    p, q = _distribution(recent), _distribution(baseline)
    keys = set(p) | set(q)
    if not keys:
        return 0.0
    midpoint = {key: (p.get(key, 0.0) + q.get(key, 0.0)) / 2.0 for key in keys}
    def kl(distribution):
        return sum(
            value * math.log2(value / midpoint[key])
            for key, value in distribution.items() if value > 0 and midpoint[key] > 0
        )
    return min(1.0, max(0.0, (kl(p) + kl(q)) / 2.0))

def regime_shift(recent, baseline, threshold=0.25):
    score = normalized_jsd(recent, baseline)
    return {"score": score, "threshold": float(threshold), "shift_detected": score >= threshold}

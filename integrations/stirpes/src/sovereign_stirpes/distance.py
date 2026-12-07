"""Pure-Python diagnostic distances and quartet additivity check."""
from __future__ import annotations
from collections import Counter
from itertools import combinations

def _jaccard_distance(a, b):
    a, b = set(a), set(b)
    return 0.0 if not (a | b) else 1.0 - len(a & b) / len(a | b)

def interleave_distance(first, second):
    """Combine survivor-set Jaccard and normalized rank-displacement distances."""
    survivor = _jaccard_distance(first.survivor_set, second.survivor_set)
    a, b = tuple(first.ranking), tuple(second.ranking)
    if not a and not b:
        rank = 0.0
    else:
        universe = sorted(set(a) | set(b))
        pos_a = {item: index for index, item in enumerate(a)}
        pos_b = {item: index for index, item in enumerate(b)}
        denom = max(1, len(universe) - 1)
        rank = sum(
            abs(pos_a.get(item, len(a)) - pos_b.get(item, len(b))) / denom
            for item in universe
        ) / len(universe)
    return (survivor + rank) / 2.0

def _wl_signature(fp):
    """One-step WL-style color multiset over supplied (node, topology-class) pairs."""
    counts = Counter((str(node), str(color)) for node, color in fp.topology)
    return tuple(sorted((node, color, count) for (node, color), count in counts.items()))

def wl_distance(first, second):
    return _jaccard_distance(_wl_signature(first), _wl_signature(second))

def wasserstein_1(first, second):
    """Empirical 1-D Wasserstein distance over sorted composite-score values."""
    left = sorted(float(value) for _, value in first.composite_scores)
    right = sorted(float(value) for _, value in second.composite_scores)
    if not left and not right:
        return 0.0
    if not left:
        left = [0.0] * len(right)
    if not right:
        right = [0.0] * len(left)
    # Integrate the absolute difference of quantile functions on a shared grid.
    n = max(len(left), len(right))
    def quantile(values, index):
        if len(values) == 1:
            return values[0]
        position = index * (len(values) - 1) / max(1, n - 1)
        low = int(position)
        high = min(low + 1, len(values) - 1)
        return values[low] + (values[high] - values[low]) * (position - low)
    return sum(abs(quantile(left, i) - quantile(right, i)) for i in range(n)) / n

def moduli_distance(first, second, weights=(1.0, 1.0, 1.0)):
    w1, w2, w3 = map(float, weights)
    if min(w1, w2, w3) < 0:
        raise ValueError("distance weights must be non-negative")
    return (
        w1 * interleave_distance(first, second)
        + w2 * wl_distance(first, second)
        + w3 * wasserstein_1(first, second)
    )

def four_point_condition(matrix, tolerance=1e-9):
    """Return (is_additive, maximum quartet gap) for a symmetric distance mapping."""
    labels = sorted({item for pair in matrix for item in pair})
    def distance(a, b):
        if a == b:
            return 0.0
        return float(matrix.get((a, b), matrix.get((b, a), 0.0)))
    gaps = []
    for a, b, c, d in combinations(labels, 4):
        sums = sorted((
            distance(a, b) + distance(c, d),
            distance(a, c) + distance(b, d),
            distance(a, d) + distance(b, c),
        ))
        gaps.append(sums[2] - sums[1])
    maximum = max(gaps, default=0.0)
    return maximum <= tolerance, maximum

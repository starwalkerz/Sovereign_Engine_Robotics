"""Deterministic pure-Python UPGMA and neighbor-joining guide trees."""
from __future__ import annotations

def _initial_matrix(labels, distances):
    matrix = {}
    for index, first in enumerate(labels):
        for second in labels[index + 1:]:
            matrix[tuple(sorted((first, second)))] = float(
                distances.get((first, second), distances.get((second, first), 0.0))
            )
    return matrix

def upgma(labels, distances):
    labels = tuple(sorted(map(str, labels)))
    if len(labels) < 2:
        return {"method": "upgma", "root": labels[0] if labels else None, "edges": []}
    matrix = _initial_matrix(labels, distances)
    clusters = {label: {"members": (label,), "height": 0.0} for label in labels}
    edges = []
    serial = 0
    while len(clusters) > 1:
        keys = sorted(clusters)
        first, second = min(
            ((a, b) for i, a in enumerate(keys) for b in keys[i + 1:]),
            key=lambda pair: (matrix.get(tuple(sorted(pair)), float("inf")), pair),
        )
        pair = tuple(sorted((first, second)))
        distance = matrix[pair]
        serial += 1
        node = f"u{serial}"
        height = distance / 2.0
        edges.extend((
            (node, first, max(0.0, height - clusters[first]["height"])),
            (node, second, max(0.0, height - clusters[second]["height"])),
        ))
        members_a = clusters[first]["members"]
        members_b = clusters[second]["members"]
        others = [key for key in keys if key not in (first, second)]
        for other in others:
            da = matrix[tuple(sorted((first, other)))]
            db = matrix[tuple(sorted((second, other)))]
            matrix[tuple(sorted((node, other)))] = (
                len(members_a) * da + len(members_b) * db
            ) / (len(members_a) + len(members_b))
        del clusters[first]
        del clusters[second]
        clusters[node] = {"members": tuple(sorted(members_a + members_b)), "height": height}
    return {"method": "upgma", "root": next(iter(clusters)), "edges": edges}

def neighbor_joining(labels, distances):
    labels = list(sorted(map(str, labels)))
    if len(labels) < 2:
        return {"method": "neighbor_joining", "root": labels[0] if labels else None, "edges": []}
    matrix = _initial_matrix(labels, distances)
    edges = []
    serial = 0
    def d(a, b):
        return 0.0 if a == b else matrix[tuple(sorted((a, b)))]
    while len(labels) > 2:
        count = len(labels)
        totals = {a: sum(d(a, b) for b in labels if b != a) for a in labels}
        candidates = [
            ((count - 2) * d(a, b) - totals[a] - totals[b], a, b)
            for i, a in enumerate(labels) for b in labels[i + 1:]
        ]
        _, first, second = min(candidates)
        pair_distance = d(first, second)
        delta = (totals[first] - totals[second]) / (count - 2)
        limb_first = max(0.0, 0.5 * (pair_distance + delta))
        limb_second = max(0.0, pair_distance - limb_first)
        serial += 1
        node = f"n{serial}"
        edges.extend(((node, first, limb_first), (node, second, limb_second)))
        for other in labels:
            if other not in (first, second):
                matrix[tuple(sorted((node, other)))] = max(
                    0.0, 0.5 * (d(first, other) + d(second, other) - pair_distance)
                )
        labels = sorted([item for item in labels if item not in (first, second)] + [node])
    first, second = labels
    edges.extend((("root", first, d(first, second) / 2.0),
                  ("root", second, d(first, second) / 2.0)))
    return {"method": "neighbor_joining", "root": "root", "edges": edges}

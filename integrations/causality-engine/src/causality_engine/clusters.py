
"""Causal event clustering."""

from .poset import CausalPoset


def causal_clusters(poset: CausalPoset):
    adjacency = {node: set() for node in poset.events}

    for source, targets in poset.edges.items():
        for target in targets:
            adjacency[source].add(target)
            adjacency[target].add(source)

    unseen = set(poset.events)
    clusters = []

    while unseen:
        start = next(iter(unseen))
        stack = [start]
        component = set()

        while stack:
            node = stack.pop()

            if node not in unseen:
                continue

            unseen.remove(node)
            component.add(node)
            stack.extend(adjacency[node] & unseen)

        clusters.append(frozenset(component))

    return tuple(sorted(clusters, key=lambda c: (-len(c), sorted(c))))

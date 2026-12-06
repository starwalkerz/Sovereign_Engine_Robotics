
"""Domain-independent measures over causal sets."""

from .poset import CausalPoset


def counting_measure(poset, elements=None):
    selected = elements if elements is not None else poset.events
    return len(selected)


def weighted_measure(poset, elements=None):
    selected = elements if elements is not None else poset.events
    return sum(poset.events[node].measure for node in selected)


def local_density(poset, elements):
    elements = tuple(elements)

    if not elements:
        return 0.0

    return weighted_measure(poset, elements) / len(elements)


def causal_fraction(poset):
    n = len(poset.events)

    if n < 2:
        return 0.0

    comparable = sum(
        1 for a in poset.events
        for b in poset.events
        if a != b and poset.reachable(a, b)
    )

    return comparable / (n * (n - 1))

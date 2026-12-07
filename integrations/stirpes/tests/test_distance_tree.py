from sovereign_stirpes import (
    fingerprint_from_mapping, moduli_distance, four_point_condition, upgma, neighbor_joining,
)

def test_distance_identity_and_tree_builders():
    first = fingerprint_from_mapping({"survivor_set": ["a"], "composite_scores": {"x": 1}})
    second = fingerprint_from_mapping({"survivor_set": ["b"], "composite_scores": {"x": 2}})
    assert moduli_distance(first, first) == 0
    assert moduli_distance(first, second) > 0
    labels = ["a", "b", "c", "d"]
    distances = {(a, b): 1.0 for i, a in enumerate(labels) for b in labels[i + 1:]}
    assert four_point_condition(distances)[0]
    assert upgma(labels, distances)["root"]
    assert neighbor_joining(labels, distances)["root"]

def test_four_point_condition_detects_nonadditive_quartet():
    distances = {
        ("a", "b"): 1, ("c", "d"): 1,
        ("a", "c"): 1, ("b", "d"): 1,
        ("a", "d"): 4, ("b", "c"): 4,
    }
    additive, gap = four_point_condition(distances)
    assert not additive and gap > 0

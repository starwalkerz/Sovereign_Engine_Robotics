import pytest
from sovereign_stirpes import fingerprint_from_mapping, canonical_form, class_hash, clade_hash

def test_canonical_hash_is_order_invariant_for_sets_and_maps():
    first = fingerprint_from_mapping({
        "survivor_set": ["b", "a"],
        "confidence_bounds": {"z": 0.2, "a": 0.1},
        "composite_scores": {"score-b": 2, "score-a": 1},
    })
    second = fingerprint_from_mapping({
        "survivor_set": ["a", "b"],
        "confidence_bounds": {"a": 0.1, "z": 0.2},
        "composite_scores": {"score-a": 1, "score-b": 2},
    })
    assert canonical_form(first) == canonical_form(second)
    assert class_hash(first) == class_hash(second)
    assert clade_hash([class_hash(first), class_hash(second)]) == clade_hash([class_hash(second), class_hash(first)])

def test_canonical_form_is_compact_utf8_and_rejects_nonfinite_values():
    fp = fingerprint_from_mapping({"metadata": {"label": "café"}})
    raw = canonical_form(fp)
    assert raw.startswith(b"{") and b" " not in raw
    assert "café".encode() in raw
    with pytest.raises(ValueError):
        fingerprint_from_mapping({"capacity": float("nan")})

def test_verdict_codes_are_closed_vocabulary():
    with pytest.raises(ValueError):
        fingerprint_from_mapping({"verdict_codes": ["VERDICT_UNKNOWN"]})

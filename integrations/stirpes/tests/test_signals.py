from sovereign_stirpes import shannon_entropy, normalized_jsd, regime_shift

def test_entropy_and_normalized_jsd_bounds():
    assert shannon_entropy([1, 1, 1, 1]) == 2.0
    assert normalized_jsd(["a", "a"], ["a", "a"]) == 0.0
    assert normalized_jsd(["a", "a"], ["b", "b"]) == 1.0
    result = regime_shift(["a", "a"], ["b", "b"], threshold=0.5)
    assert result["shift_detected"]

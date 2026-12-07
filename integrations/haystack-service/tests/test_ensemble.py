import pytest

from sovereign_haystack import InterpreterDisagreement, InterpreterEnsemble


class Stub:
    def __init__(self, value=None, error=None):
        self.value = value
        self.error = error
        self.calls = 0

    def interpret(self, skill, context, task):
        self.calls += 1
        if self.error:
            raise self.error
        return self.value


def test_primary_fallback_uses_secondary_only_after_failure():
    first = Stub(error=RuntimeError("offline"))
    second = Stub({"proposal": 1})
    result = InterpreterEnsemble(first, second).interpret(None, None, None)
    assert result == {"proposal": 1}
    assert first.calls == second.calls == 1


def test_primary_fallback_does_not_call_secondary_on_success():
    first = Stub({"proposal": 1})
    second = Stub({"proposal": 2})
    result = InterpreterEnsemble(first, second).interpret(None, None, None)
    assert result == {"proposal": 1}
    assert first.calls == 1
    assert second.calls == 0


def test_consensus_accepts_identical_json_independent_of_key_order():
    first = Stub({"a": 1, "b": 2})
    second = Stub({"b": 2, "a": 1})
    assert InterpreterEnsemble(first, second, mode="consensus").interpret(None, None, None) == {"a": 1, "b": 2}


def test_consensus_fails_closed_on_disagreement():
    first = Stub({"proposal": 1})
    second = Stub({"proposal": 2})
    with pytest.raises(InterpreterDisagreement):
        InterpreterEnsemble(first, second, mode="consensus").interpret(None, None, None)


def test_unknown_mode_is_rejected():
    with pytest.raises(ValueError):
        InterpreterEnsemble(Stub({}), Stub({}), mode="merge")

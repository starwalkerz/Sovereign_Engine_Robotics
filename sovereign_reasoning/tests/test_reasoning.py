import pytest
from sovereign_reasoning import Fact, Rule, Ontology, ReasoningEngine, TwinCycleRuntime
from sovereign_reasoning.core import Atom, RuleEngine
from sovereign_reasoning.expressions import NamedClass, Intersection, Exists, ForAll


def test_forward_chaining_and_provenance():
    ontology = Ontology("urn:test")
    ontology.add_fact("parent", "alice", "bob")
    ontology.add_fact("parent", "bob", "cara")
    ontology.add_rule(Rule("ancestor_step", (Atom("parent", ("?x", "?y")),), Atom("ancestor", ("?x", "?y"))))
    ontology.add_rule(Rule("ancestor_transitive", (Atom("ancestor", ("?x", "?y")), Atom("parent", ("?y", "?z"))), Atom("ancestor", ("?x", "?z"))))
    result = ReasoningEngine().run(ontology)
    assert Fact("ancestor", ("alice", "cara"), "inferred:ancestor_transitive") in result.facts
    assert any(d.rule_name == "ancestor_transitive" for d in result.derivations)
    assert result.converged


def test_twin_cycle_runtime():
    ontology = Ontology("urn:twin")
    ontology.add_fact("p", "x")
    ontology.add_rule(Rule("derive_q", (Atom("p", ("?x",)),), Atom("q", ("?x",))))
    report = TwinCycleRuntime().step(ontology)
    assert report.meta.converged
    assert report.meta.derived_count == 1


def test_set_expression_semantics():
    class I:
        domain = {"alice", "bob", "cara"}
        classes = {"Person": {"alice", "bob"}, "Adult": {"alice"}}
        properties = {"hasChild": {("alice", "bob"), ("bob", "cara")}}
    assert Intersection((NamedClass("Person"), NamedClass("Adult"))).evaluate(I()) == {"alice"}
    assert Exists("hasChild", NamedClass("Person")).evaluate(I()) == {"alice"}
    assert ForAll("hasChild", NamedClass("Person")).evaluate(I()) == {"alice", "cara"}  # Universal restriction is vacuously true for individuals with no successors.


def test_duplicate_rule_rejected():
    ontology = Ontology("urn:dup")
    atom = Atom("p", ("?x",))
    ontology.add_rule(Rule("r", (atom,), atom))
    with pytest.raises(ValueError): ontology.add_rule(Rule("r", (atom,), atom))


def test_explicit_contradiction_is_reported_not_hidden():
    ontology = Ontology("urn:contradiction")
    ontology.add_fact("isHuman", "alice")
    ontology.add_fact("not:isHuman", "alice")
    report = TwinCycleRuntime().step(ontology)
    assert report.meta.recommendation == "review_explicit_contradictions"
    assert any("explicit negation" in warning for warning in report.meta.warnings)


def test_kairos_scheduler_is_host_driven():
    from sovereign_reasoning.kairos import CycleScheduler, TwinCycleSchedule
    scheduler = CycleScheduler(TwinCycleSchedule(reasoning_hz=2.0, meta_hz=0.5))
    assert scheduler.due(0.0) == (True, True)
    assert scheduler.due(0.1) == (False, False)
    assert scheduler.due(0.5) == (True, False)
    assert scheduler.due(2.0) == (True, True)


def test_mixed_literal_types_have_deterministic_order():
    from sovereign_reasoning.core import RuleEngine
    result = RuleEngine().closure({Fact("value", (1,)), Fact("value", ("one",))})
    assert len(result.facts) == 2


def test_unsafe_rule_head_variable_rejected():
    from sovereign_reasoning.core import Atom
    with pytest.raises(ValueError):
        Rule("unsafe", (Atom("p", ("?x",)),), Atom("q", ("?missing",)))


def test_llm_proposal_requires_explicit_approval():
    from sovereign_reasoning import OntologyProposal
    ontology = Ontology("urn:llm")
    proposal = OntologyProposal(facts=(Fact("candidate", ("x",)),))
    denied = proposal.apply(ontology)
    assert not denied.accepted
    assert not ontology.facts
    accepted = proposal.apply(ontology, approved=True)
    assert accepted.accepted
    assert Fact("candidate", ("x",)) in ontology.facts

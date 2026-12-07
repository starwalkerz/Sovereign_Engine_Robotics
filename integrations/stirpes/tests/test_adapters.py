"""Adapters tested against the actual repository artifact classes."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
for source in (
    ROOT / "sovereign_reasoning" / "src",
    ROOT / "integrations" / "causality-engine" / "src",
    ROOT / "integrations" / "sovereign_transformer" / "src",
):
    sys.path.insert(0, str(source))

from sovereign_reasoning.core import Fact, Derivation
from sovereign_reasoning.reasoning import ReasoningResult
from sovereign_reasoning.meta_reasoning import MetaAssessment
from causality_engine import CausalEvent, CausalPoset, profile as causal_profile
from sovereign_transformer import CompactGraphTransformer, TransformerConfig
from sovereign.harness.authorization import AuthorizationDecision
from sovereign_robotics.safety.validation import SafetyDecision, SafetyDecisionStatus
from sovereign_stirpes import (
    reasoning_result_fingerprint, causal_poset_fingerprint, transformer_output_fingerprint,
    execution_verdict_fingerprint,
)

def test_actual_reasoning_result_and_meta_assessment_adapter():
    fact_a = Fact("parent", ("alice", "bob"))
    fact_b = Fact("ancestor", ("alice", "bob"))
    derivation = Derivation(fact_b, "parent_to_ancestor", (fact_a,), 1)
    result = ReasoningResult(frozenset({fact_a, fact_b}), (derivation,), 1, True, (fact_b,))
    meta = MetaAssessment(True, 1, 1, 0, (), "accept_fixpoint")
    fp = reasoning_result_fingerprint(result, meta)
    assert fp.topology_type == "reasoning_fact_graph"
    assert fp.convergence_depth == 1
    assert fp.verdict_codes == ("VERDICT_PASS",)
    assert len(fp.survivor_set) == 2

def test_actual_causal_poset_adapter_is_read_only():
    poset = CausalPoset()
    poset.add_event(CausalEvent("a", timestamp=1.0, measure=1.0, metadata={"confidence": 0.9}))
    poset.add_event(CausalEvent("b", timestamp=2.0, measure=2.0, metadata={"confidence": 0.8}))
    poset.add_event(CausalEvent("c", timestamp=3.0, measure=1.5))
    poset.add_relation("a", "b")
    poset.add_relation("b", "c")
    before = {key: set(value) for key, value in poset.edges.items()}
    profiles = [causal_profile(poset, "b")]
    fp = causal_poset_fingerprint(poset, profiles=profiles)
    after = {key: set(value) for key, value in poset.edges.items()}
    assert fp.topology_type == "causal_poset"
    assert fp.ranking == ("a", "b", "c")
    assert fp.capacity == 4.5
    assert fp.convergence_depth == 2
    assert before == after

def test_actual_compact_graph_transformer_completed_output_adapter():
    model = CompactGraphTransformer(TransformerConfig(vocab_size=7, d_model=8, heads=2, seed=13))
    output = model.probabilities([1, 2, 3])
    fp = transformer_output_fingerprint(output, token_ids=[1, 2, 3], config=model.config)
    assert fp.topology_type == "transformer_attention"
    assert fp.entropy_bits[0] >= 0
    assert fp.entropy_bits[1] >= 0
    assert fp.survivor_set == ("1", "2", "3")
    assert fp.ranking


def test_actual_authorization_and_robotics_safety_verdict_adapters():
    authorization = AuthorizationDecision(
        authorized=True, plan_id="plan-1", reservation_id="reservation-1",
        policy_version="policy-v1", reason="authorized",
    )
    safety = SafetyDecision(
        status=SafetyDecisionStatus.REJECTED,
        actuator_id="arm-1", command_id="cmd-1", reasons=("interlock open",),
    )
    assert execution_verdict_fingerprint(authorization).verdict_codes == ("VERDICT_PASS",)
    assert execution_verdict_fingerprint(safety).verdict_codes == ("VERDICT_SAFETY_VETO",)

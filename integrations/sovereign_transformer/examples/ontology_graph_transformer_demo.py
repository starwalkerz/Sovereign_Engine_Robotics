"""Runnable end-to-end ontology / graph-transformer / proposal demo."""
from sovereign_transformer import (
    TransformerConfig, CompactGraphTransformer, OntologyFSM,
    graph_attention_bias, laplacian_positional_encodings,
    TransformerProposal, AuthorizedActionEvent, verify_causal_transition,
)

# Tiny equipment-state ontology. Token ids map to the listed vocabulary.
triples = [
    ("robot", "has_state", "idle"),
    ("robot", "can_transition", "grasping"),
    ("grasping", "can_transition", "holding"),
]
vocabulary = ["observe", "idle", "grasping", "holding", "move"]
node_order = ["robot", "idle", "grasping"]
bias = graph_attention_bias(triples, nodes=node_order, unreachable_bias=-2.0)
# Pad/truncate spectral encodings to model width.
raw = laplacian_positional_encodings(triples, dimensions=4, nodes=node_order)
encoding = [row + [0.0] * 4 for row in raw]

fsm = OntologyFSM.from_ontology(
    predicates={"has_state", "can_transition"},
    entity_types={"idle", "grasping", "holding"},
    transitions=[("start", "idle", "ready"), ("ready", "grasping", "grasp"), ("grasp", "holding", "done")],
    start_state="start", accepting_states={"done"},
)
model = CompactGraphTransformer(TransformerConfig(vocab_size=len(vocabulary), d_model=8, heads=2, seed=13))
token_ids = [0, 1, 2]
# Bias is sized to the token sequence; the ontology-derived encoding is likewise aligned.
result = model.probabilities(token_ids, graph_bias=bias, logit_mask=fsm.logit_mask("ready", vocabulary), laplacian_encoding=encoding)
chosen = vocabulary[max(range(len(result["probabilities"])), key=result["probabilities"].__getitem__)]
print("chosen next symbol:", chosen)
print("probabilities:", dict(zip(vocabulary, result["probabilities"])))

pre = [TransformerProposal("robot_state", ("robot", "idle"), .96, "demo-model", (), 1.0)]
action = AuthorizedActionEvent("evt-1", "grasp", "demo-kernel-approval", 2.0)
post = [TransformerProposal("robot_state", ("robot", "holding"), .94, "demo-model", (), 3.0)]
record = verify_causal_transition(pre, action, post, expected_effects=[("robot_state", ("robot", "holding"))])
print("causal verification:", record.status, "-", record.explanation)

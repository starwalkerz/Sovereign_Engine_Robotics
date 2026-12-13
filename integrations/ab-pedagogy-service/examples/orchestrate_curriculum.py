from sovereign_ab_pedagogy import PedagogyClient, Provenance
from sovereign_ab_pedagogy.prime_rl_bridge import axis1_curriculum, closed_book_eval

client=PedagogyClient()
unit={"unit_id":"robotics-grasp-01","domain":"robotics","steps":["observe","plan","grasp"]}
telemetry={"learner_id":"agent-a","step_success_rates":[],"retrieval_accuracy":[],"you_do_accuracy":[]}
# Provenance is supplied by the host; this adapter never fabricates it.
provenance=Provenance("robotics","session-001","sha256:host-provided-context-digest")
provenance_payload={"domain_id":provenance.domain_id,"context_id":provenance.context_id,"context_hash":provenance.context_hash}
step=client.axis1_step({**unit,"telemetry":telemetry,"step_index":0,"provenance":provenance_payload})
print(axis1_curriculum(unit,step,provenance))
print(closed_book_eval(unit["unit_id"],{"assessment":"recall_without_context"},provenance))
print("Use host provenance for Eros/Psyche proposals:",provenance)

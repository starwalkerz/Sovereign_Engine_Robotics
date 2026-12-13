from __future__ import annotations
from typing import Any, Mapping
from .contracts import Provenance, require_verified_mastery

def _provenance(p:Provenance)->dict[str,str]:
    return {"domain_id":p.domain_id,"context_id":p.context_id,"context_hash":p.context_hash}

def axis1_curriculum(unit:Mapping[str,Any],step_state:Mapping[str,Any],provenance:Provenance)->dict[str,Any]:
    if step_state.get("axis_state")!="axis_1_ausbildung" or step_state.get("permitted") is not True: raise PermissionError("Axis 1 step not permitted")
    return {"environment":"prime-envs/foundational","training_mode":"sft_then_rl","unit_id":unit["unit_id"],"step_index":step_state.get("step_index"),"step_constraints":{"ordered":True,"require_previous_step_success":0.80},"sampling":{"temperature":0.1,"cold_call":"hard_negative_trajectory_sampling","show_call":"reward_model_error_analysis"},"evaluation":{"closed_book":True,"hints":False,"external_context":False},"provenance":_provenance(provenance),"promotion":{"target_environment":"agentic-open-ended","requires_mastery_eval_pass_rate":0.90,"automatic_promotion":False}}

def closed_book_eval(unit_id:str,task_payload:Mapping[str,Any],provenance:Provenance)->dict[str,Any]:
    return {"task":"eval","unit_id":unit_id,"payload":dict(task_payload),"context_policy":{"closed_book":True,"external_context":False,"hints":False,"chain_of_thought_scaffolds":False},"provenance":_provenance(provenance),"promotion_threshold":0.90}

def axis2_rollout(gate_state:Mapping[str,Any],provenance:Provenance)->dict[str,Any]:
    cert=require_verified_mastery(gate_state)
    if gate_state.get("axis_state")!="axis_2_bildung": raise PermissionError("Axis 2 not unlocked")
    for key,value in _provenance(provenance).items():
        if cert.get(key)!=value: raise PermissionError(f"mastery certificate {key} provenance mismatch")
    return {"environment":"agentic-open-ended","rollout":{"temperature":0.8,"multi_turn":True,"exploratory":True,"scripted_steps":False},"provenance":_provenance(provenance),"promotion":{"requires_external_authorization":True}}

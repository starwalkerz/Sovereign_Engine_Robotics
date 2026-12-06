import pytest
from sovereign_transformer import TransformerConfig, CompactGraphTransformer, TransformerProposal, AuthorizedActionEvent, verify_causal_transition, accept_proposals

def proposal(pred,args,conf,ts): return TransformerProposal(pred,args,conf,'test-model',(),ts)
def test_proposal_immutable_and_threshold():
    p=proposal('state',('robot','idle'),.9,1.0)
    with pytest.raises(Exception): p.confidence=.1
    accepted,rejected=accept_proposals([p,proposal('state',('robot','moving'),.2,1.1)],.7,arities={'state':2})
    assert accepted==[p] and rejected[0][1]=='below_threshold'

def test_arity_and_contradiction_checks():
    p=proposal('ready',('robot',),.9,1)
    assert accept_proposals([p],.5,arities={'ready':2})[1][0][1]=='arity_mismatch'
    q=proposal('ready',('robot',),.9,1)
    assert accept_proposals([q],.5,existing_facts={('not_ready',('robot',))})[1][0][1]=='contradiction'

def test_causal_order_and_status():
    pre=[proposal('state',('robot','idle'),.9,1)]
    action=AuthorizedActionEvent('a1','grasp','kernel',2)
    post=[proposal('state',('robot','holding'),.9,3)]
    rec=verify_causal_transition(pre,action,post,[('state',('robot','holding'))])
    assert rec.status=='verified'
    bad=verify_causal_transition(pre,AuthorizedActionEvent('a2','grasp','kernel',1),post,[('state',('robot','holding'))])
    assert bad.status=='inconclusive'

def test_transformer_forward_and_mask():
    model=CompactGraphTransformer(TransformerConfig(vocab_size=4,d_model=4,heads=2,seed=1))
    result=model.probabilities([0,1],logit_mask=[True,False,True,False])
    assert result['probabilities'][1]==0.0 and result['probabilities'][3]==0.0
    before=model.output_bias[:]; model.train_output_bias([0,1],2,steps=2)
    assert model.output_bias != before

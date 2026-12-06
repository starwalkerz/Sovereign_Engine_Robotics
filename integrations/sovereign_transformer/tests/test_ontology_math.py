import math
from sovereign_transformer.ontology_math import shortest_path_distances, graph_attention_bias, cosine_similarity, personalized_pagerank, OntologyFSM
from sovereign_transformer.core.attention import apply_logit_mask, softmax

def graph(): return [("a","r","b"),("b","r","c"),("x","r","y")]
def test_shortest_path_and_bias():
    nodes,d=shortest_path_distances(graph(),directed=False)
    ix={n:i for i,n in enumerate(nodes)}
    assert d[ix['a']][ix['c']]==2
    bias=graph_attention_bias(graph(),nodes=['a','b','c'],directed=False)
    assert bias[0][0]==0 and bias[0][2]==-2

def test_cosine_similarity_exact():
    assert abs(cosine_similarity([1,0],[2,0])-1)<1e-12
    assert abs(cosine_similarity([1,0],[0,1]))<1e-12

def test_pagerank_converges_and_normalizes():
    rank=personalized_pagerank(graph(),['a'])
    assert abs(sum(rank.values())-1)<1e-8
    assert rank['a']>rank['y']

def test_fsm_mask_assigns_exact_zero_to_illegal_tokens():
    fsm=OntologyFSM([('s','allowed','t')],start_state='s')
    mask=fsm.logit_mask('s',['allowed','forbidden'])
    probs=softmax(apply_logit_mask([2.0,100.0],mask))
    assert probs[1] == 0.0 and probs[0] == 1.0

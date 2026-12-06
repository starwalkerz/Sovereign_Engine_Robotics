"""Bounded graph retrieval and exact vector similarity."""
from __future__ import annotations
from collections import deque
import math

def cosine_similarity(a,b):
    if len(a)!=len(b) or not a: raise ValueError("vectors must have equal non-zero length")
    na=math.sqrt(sum(x*x for x in a)); nb=math.sqrt(sum(x*x for x in b))
    if na==0 or nb==0: return 0.0
    return sum(x*y for x,y in zip(a,b))/(na*nb)

def rank_prototypes(query_embedding, prototypes, top_k=5):
    if top_k<1: raise ValueError("top_k must be positive")
    ranked=[(name,cosine_similarity(query_embedding,vec)) for name,vec in prototypes.items()]
    return sorted(ranked,key=lambda x:(-x[1],x[0]))[:top_k]

def _adjacency(triples):
    adj={}
    for s,p,o in triples: adj.setdefault(s,set()).add(o); adj.setdefault(o,set()).add(s)
    return adj

def khop_subgraph(triples, seeds, hops=2, max_nodes=100):
    if hops<0 or max_nodes<1: raise ValueError("invalid traversal bounds")
    adj=_adjacency(triples); seen=set(seeds); q=deque((s,0) for s in seeds)
    while q and len(seen)<max_nodes:
        node,depth=q.popleft()
        if depth>=hops: continue
        for nxt in sorted(adj.get(node,())):
            if nxt not in seen:
                seen.add(nxt); q.append((nxt,depth+1))
                if len(seen)>=max_nodes: break
    return [t for t in triples if t[0] in seen and t[2] in seen]

def personalized_pagerank(triples, seeds, damping=0.85, iterations=100, tolerance=1e-10):
    if not 0 <= damping < 1: raise ValueError("damping must be in [0,1)")
    nodes,adj=sorted({x for t in triples for x in (t[0],t[2])}),_adjacency(triples)
    if not nodes: return {}
    seed_set=set(seeds)&set(nodes)
    if not seed_set: raise ValueError("at least one seed must exist in graph")
    n=len(nodes); teleport={x:(1/len(seed_set) if x in seed_set else 0.0) for x in nodes}
    rank=dict(teleport)
    for _ in range(iterations):
        new={x:(1-damping)*teleport[x] for x in nodes}; dangling=sum(rank[x] for x in nodes if not adj.get(x))
        for x in nodes:
            neighbors=adj.get(x,())
            if neighbors:
                share=damping*rank[x]/len(neighbors)
                for y in neighbors: new[y]+=share
        for x in nodes: new[x]+=damping*dangling*teleport[x]
        delta=sum(abs(new[x]-rank[x]) for x in nodes); rank=new
        if delta<tolerance: break
    return rank

def retrieve_graph_context(triples, query_embedding, prototypes, top_k=5, hops=2, max_nodes=100):
    ranked=rank_prototypes(query_embedding,prototypes,top_k)
    seeds=[name for name,score in ranked]
    ppr=personalized_pagerank(triples,seeds)
    subgraph=khop_subgraph(triples,seeds,hops,max_nodes)
    return {"matches":ranked,"pagerank":ppr,"triples":subgraph}

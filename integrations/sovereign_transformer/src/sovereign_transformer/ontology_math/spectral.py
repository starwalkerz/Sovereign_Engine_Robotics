"""Pure-Python graph distances, Laplacian and spectral encodings."""
from __future__ import annotations
from collections import deque
import math

def graph_from_triples(triples):
    nodes=set(); adj={}
    for s,p,o in triples:
        nodes.update((s,o)); adj.setdefault(s,set()).add(o); adj.setdefault(o,set())
    return sorted(nodes),adj

def shortest_path_distances(triples, directed=True, unreachable=math.inf):
    nodes,adj=graph_from_triples(triples); result=[]
    if not directed:
        for s,outs in list(adj.items()):
            for o in outs: adj[o].add(s)
    for source in nodes:
        dist={n:unreachable for n in nodes}; dist[source]=0; q=deque([source])
        while q:
            u=q.popleft()
            for v in adj.get(u,()):
                if dist[v] == unreachable: dist[v]=dist[u]+1; q.append(v)
        result.append([dist[n] for n in nodes])
    return nodes,result

def graph_attention_bias(triples, nodes=None, unreachable_bias=-4.0, distance_scale=1.0, directed=False):
    found,dist=shortest_path_distances(triples,directed=directed)
    nodes=list(nodes) if nodes is not None else found
    index={n:i for i,n in enumerate(found)}
    if any(n not in index for n in nodes): raise ValueError("requested node absent from graph")
    bias=[]
    for a in nodes:
        row=[]
        for b in nodes:
            d=dist[index[a]][index[b]]
            row.append(unreachable_bias if math.isinf(d) else -distance_scale*float(d))
        bias.append(row)
    return bias

def graph_laplacian(triples, nodes=None, directed=False):
    found,adj=graph_from_triples(triples); nodes=list(nodes) if nodes is not None else found
    if not directed:
        for u,outs in list(adj.items()):
            for v in outs: adj[v].add(u)
    if any(n not in adj for n in nodes): raise ValueError("requested node absent from graph")
    matrix=[]
    for u in nodes:
        row=[]
        for v in nodes:
            if u==v: row.append(float(len(adj[u])))
            else: row.append(-1.0 if v in adj[u] else 0.0)
        matrix.append(row)
    return matrix

def jacobi_eigenvectors(matrix, iterations=100, tolerance=1e-10):
    n=len(matrix)
    if any(len(r)!=n for r in matrix): raise ValueError("matrix must be square")
    a=[list(map(float,r)) for r in matrix]; v=[[1.0 if i==j else 0.0 for j in range(n)] for i in range(n)]
    for _ in range(iterations):
        p,q=max(((i,j) for i in range(n) for j in range(i+1,n)),key=lambda ij:abs(a[ij[0]][ij[1]]),default=(0,0))
        if p==q or abs(a[p][q])<tolerance: break
        phi=0.5*math.atan2(2*a[p][q],a[q][q]-a[p][p]); c=math.cos(phi); s=math.sin(phi)
        app=c*c*a[p][p]-2*s*c*a[p][q]+s*s*a[q][q]
        aqq=s*s*a[p][p]+2*s*c*a[p][q]+c*c*a[q][q]
        for k in range(n):
            if k not in (p,q):
                akp=c*a[k][p]-s*a[k][q]; akq=s*a[k][p]+c*a[k][q]
                a[k][p]=a[p][k]=akp; a[k][q]=a[q][k]=akq
        a[p][p]=app; a[q][q]=aqq; a[p][q]=a[q][p]=0.0
        for k in range(n):
            vkp=c*v[k][p]-s*v[k][q]; vkq=s*v[k][p]+c*v[k][q]
            v[k][p]=vkp; v[k][q]=vkq
    pairs=sorted(((a[i][i],[v[r][i] for r in range(n)]) for i in range(n)),key=lambda x:x[0])
    return [x[0] for x in pairs],[x[1] for x in pairs]

def laplacian_positional_encodings(triples, dimensions=4, nodes=None):
    if dimensions < 1: raise ValueError("dimensions must be positive")
    lap=graph_laplacian(triples,nodes=nodes); vals,vecs=jacobi_eigenvectors(lap)
    # Drop the lowest eigenvector (normally the constant component).
    selected=vecs[1:1+dimensions]
    n=len(lap)
    return [[selected[d][i] if d<len(selected) else 0.0 for d in range(dimensions)] for i in range(n)]

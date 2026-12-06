"""Graph-biased scaled dot-product and multi-head self-attention."""
from __future__ import annotations
import math
from typing import Sequence


def softmax(values: Sequence[float]) -> list[float]:
    if not values: return []
    if all(x == -math.inf for x in values): return [0.0] * len(values)
    m=max(x for x in values if x != -math.inf)
    ex=[0.0 if x == -math.inf else math.exp(x-m) for x in values]
    z=sum(ex)
    return [x/z for x in ex]


def apply_logit_mask(logits: Sequence[float], mask: Sequence[bool | float] | None) -> list[float]:
    if mask is None: return [float(x) for x in logits]
    if len(mask) != len(logits): raise ValueError("mask length must equal logits length")
    result=[]
    for value, allowed in zip(logits, mask):
        ok = bool(allowed) if isinstance(allowed, bool) else float(allowed) > 0.0
        result.append(float(value) if ok else -math.inf)
    if all(x == -math.inf for x in result): raise ValueError("mask disallows every logit")
    return result


def scaled_dot_product_attention(q, k, v, graph_bias=None, key_mask=None):
    """Inputs are sequence-major lists: q[t][d], k[t][d], v[t][dv]."""
    n=len(q)
    if len(k)!=n or len(v)!=n or not n: raise ValueError("q, k and v sequence lengths must match and be non-empty")
    dk=len(q[0]); dv=len(v[0])
    if any(len(x)!=dk for x in q+k) or any(len(x)!=dv for x in v): raise ValueError("ragged attention input")
    if graph_bias is not None and (len(graph_bias)!=n or any(len(r)!=n for r in graph_bias)): raise ValueError("graph bias must be square sequence matrix")
    if key_mask is not None and len(key_mask)!=n: raise ValueError("key mask length mismatch")
    outputs=[]; maps=[]
    for i in range(n):
        scores=[]
        for j in range(n):
            s=sum(q[i][d]*k[j][d] for d in range(dk))/math.sqrt(dk)
            if graph_bias is not None: s += float(graph_bias[i][j])
            if key_mask is not None and not key_mask[j]: s=-math.inf
            scores.append(s)
        weights=softmax(scores)
        maps.append(weights)
        outputs.append([sum(weights[j]*v[j][d] for j in range(n)) for d in range(dv)])
    return outputs,maps


def multi_head_self_attention(x, heads=1, graph_bias=None, key_mask=None):
    if not x or heads < 1: raise ValueError("non-empty input and positive head count required")
    width=len(x[0])
    if width % heads: raise ValueError("embedding width must be divisible by heads")
    head_width=width//heads; combined=[[] for _ in x]; maps=[]
    # Identity projections keep the primitive transparent; transformer blocks
    # can replace these with learned projections in a future compatible version.
    for h in range(heads):
        part=[row[h*head_width:(h+1)*head_width] for row in x]
        out,attn=scaled_dot_product_attention(part,part,part,graph_bias,key_mask)
        maps.append(attn)
        for i in range(len(x)): combined[i].extend(out[i])
    return combined,maps

"""Compact deterministic-initialized graph-biased transformer inference model."""
from __future__ import annotations
import math, random
from dataclasses import dataclass
from typing import Sequence
from .attention import multi_head_self_attention, apply_logit_mask, softmax

@dataclass(frozen=True)
class TransformerConfig:
    vocab_size: int
    d_model: int = 8
    heads: int = 2
    hidden_size: int = 16
    max_length: int = 128
    seed: int = 7
    def __post_init__(self):
        if self.vocab_size < 2 or self.d_model < 1 or self.heads < 1 or self.d_model % self.heads:
            raise ValueError("invalid transformer dimensions")
        if self.hidden_size < 1 or self.max_length < 1: raise ValueError("hidden_size and max_length must be positive")

class CompactGraphTransformer:
    """Small pure-Python model; intended for experiments, not production-scale training."""
    def __init__(self, config: TransformerConfig):
        self.config=config; rng=random.Random(config.seed); d=config.d_model
        scale=1/math.sqrt(d)
        self.embedding=[[rng.uniform(-scale,scale) for _ in range(d)] for _ in range(config.vocab_size)]
        self.position=[[math.sin((p+1)/(10000**(2*(i//2)/d))) if i%2==0 else math.cos((p+1)/(10000**(2*(i//2)/d))) for i in range(d)] for p in range(config.max_length)]
        self.w1=[[rng.uniform(-scale,scale) for _ in range(config.hidden_size)] for _ in range(d)]
        self.b1=[0.0]*config.hidden_size
        self.w2=[[rng.uniform(-1/math.sqrt(config.hidden_size),1/math.sqrt(config.hidden_size)) for _ in range(d)] for _ in range(config.hidden_size)]
        self.b2=[0.0]*d
        self.output=[[rng.uniform(-scale,scale) for _ in range(config.vocab_size)] for _ in range(d)]
        self.output_bias=[0.0]*config.vocab_size

    def forward(self, token_ids: Sequence[int], graph_bias=None, key_mask=None, laplacian_encoding=None):
        if not token_ids or len(token_ids)>self.config.max_length: raise ValueError("token sequence empty or exceeds max_length")
        x=[]
        for p,t in enumerate(token_ids):
            if not 0 <= t < self.config.vocab_size: raise ValueError(f"unknown token id: {t}")
            row=[self.embedding[t][i]+self.position[p][i] for i in range(self.config.d_model)]
            if laplacian_encoding is not None:
                if len(laplacian_encoding)!=len(token_ids) or len(laplacian_encoding[p])!=self.config.d_model: raise ValueError("Laplacian encoding shape mismatch")
                row=[a+float(b) for a,b in zip(row,laplacian_encoding[p])]
            x.append(row)
        attended, maps=multi_head_self_attention(x,self.config.heads,graph_bias,key_mask)
        hidden=[]
        for row in attended:
            norm=_layer_norm([a+b for a,b in zip(row, x[len(hidden)])])
            h=[_gelu(sum(norm[i]*self.w1[i][j] for i in range(self.config.d_model))+self.b1[j]) for j in range(self.config.hidden_size)]
            projected=[sum(h[j]*self.w2[j][i] for j in range(self.config.hidden_size))+self.b2[i] for i in range(self.config.d_model)]
            hidden.append(_layer_norm([a+b for a,b in zip(projected,norm)]))
        logits=[sum(hidden[-1][i]*self.output[i][j] for i in range(self.config.d_model))+self.output_bias[j] for j in range(self.config.vocab_size)]
        return {"logits":logits,"attention":maps,"hidden":hidden,"embedding":hidden[-1]}

    def probabilities(self, token_ids, graph_bias=None, key_mask=None, logit_mask=None, laplacian_encoding=None):
        result=self.forward(token_ids,graph_bias,key_mask,laplacian_encoding)
        masked=apply_logit_mask(result["logits"],logit_mask)
        result["masked_logits"]=masked; result["probabilities"]=softmax(masked)
        return result

    def train_output_bias(self, token_ids, target_id, learning_rate=0.01, steps=1):
        """Tiny deterministic SGD hook updating only output bias; no hidden autograd claim."""
        if not 0 <= target_id < self.config.vocab_size: raise ValueError("target id out of range")
        for _ in range(steps):
            logits=self.forward(token_ids)["logits"]; probs=softmax(logits)
            for i,p in enumerate(probs): self.output_bias[i] -= learning_rate*(p-(1.0 if i==target_id else 0.0))


def _gelu(x): return 0.5*x*(1+math.tanh(math.sqrt(2/math.pi)*(x+0.044715*x**3)))
def _layer_norm(x,eps=1e-5):
    mean=sum(x)/len(x); var=sum((v-mean)**2 for v in x)/len(x); inv=1/math.sqrt(var+eps)
    return [(v-mean)*inv for v in x]

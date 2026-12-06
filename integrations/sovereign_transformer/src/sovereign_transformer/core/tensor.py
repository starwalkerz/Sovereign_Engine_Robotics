"""Small reverse-mode tensor engine using only Python scalars and lists."""
from __future__ import annotations

import math
from typing import Iterable, Sequence


def _size(shape: tuple[int, ...]) -> int:
    n = 1
    for d in shape:
        if d < 0:
            raise ValueError("negative dimension")
        n *= d
    return n


class Tensor:
    """Dense tensor with a compact operation graph; supports scalar and 1D/2D ops.

    Data and gradients are flat row-major lists. Broadcasting is intentionally
    limited to equal shapes or scalar tensors to keep semantics explicit.
    """
    def __init__(self, data: Iterable[float] | float, shape: Sequence[int] | None = None,
                 requires_grad: bool = False, _children=(), _op: str = ""):
        if isinstance(data, (int, float)):
            values = [float(data)]
            inferred = ()
        else:
            values = [float(x) for x in data]
            inferred = (len(values),)
        self.shape = tuple(shape) if shape is not None else inferred
        if _size(self.shape) != len(values):
            raise ValueError("data length does not match shape")
        self.data = values
        self.grad = [0.0] * len(values)
        self.requires_grad = bool(requires_grad)
        self._prev = tuple(_children)
        self._op = _op
        self._backward = lambda: None

    @classmethod
    def from_rows(cls, rows: Sequence[Sequence[float]], requires_grad: bool = False) -> "Tensor":
        if not rows or not rows[0] or any(len(r) != len(rows[0]) for r in rows):
            raise ValueError("matrix must be non-empty and rectangular")
        return cls((x for row in rows for x in row), (len(rows), len(rows[0])), requires_grad)

    def rows(self) -> list[list[float]]:
        if len(self.shape) != 2:
            raise ValueError("rows() requires a matrix")
        r, c = self.shape
        return [self.data[i*c:(i+1)*c] for i in range(r)]

    def _binary(self, other, op, name):
        other = other if isinstance(other, Tensor) else Tensor(other)
        if self.shape != other.shape and other.shape != () and self.shape != ():
            raise ValueError("only equal-shape or scalar broadcasting is supported")
        n = max(len(self.data), len(other.data))
        a = self.data if len(self.data) == n else self.data * n
        b = other.data if len(other.data) == n else other.data * n
        out = Tensor([op(x, y) for x, y in zip(a, b)], self.shape if self.shape != () else other.shape,
                     self.requires_grad or other.requires_grad, (self, other), name)
        def back():
            if self.requires_grad:
                for i, g in enumerate(out.grad):
                    j = i if len(self.grad)>1 else 0
                    rhs = other.data[i if len(other.data)>1 else 0]
                    self.grad[j] += g * (rhs if name == "mul" else 1.0)
            if other.requires_grad:
                for i, g in enumerate(out.grad):
                    j = i if len(other.grad)>1 else 0
                    lhs = self.data[i if len(self.data)>1 else 0]
                    other.grad[j] += g * (lhs if name == "mul" else 1.0)
        out._backward = back
        return out

    def __add__(self, other): return self._binary(other, lambda a,b:a+b, "add")
    __radd__ = __add__
    def __mul__(self, other): return self._binary(other, lambda a,b:a*b, "mul")
    __rmul__ = __mul__
    def __neg__(self): return self * -1.0
    def __sub__(self, other): return self + (-other if isinstance(other, Tensor) else -float(other))
    def __truediv__(self, other): return self * (1.0 / float(other))

    def matmul(self, other: "Tensor") -> "Tensor":
        if len(self.shape) != 2 or len(other.shape) != 2 or self.shape[1] != other.shape[0]:
            raise ValueError("matmul expects compatible 2D tensors")
        a, b = self.rows(), other.rows()
        m, k, n = self.shape[0], self.shape[1], other.shape[1]
        vals = [sum(a[i][p]*b[p][j] for p in range(k)) for i in range(m) for j in range(n)]
        out = Tensor(vals, (m,n), self.requires_grad or other.requires_grad, (self,other), "matmul")
        def back():
            if self.requires_grad:
                for i in range(m):
                    for p in range(k):
                        self.grad[i*k+p] += sum(out.grad[i*n+j]*b[p][j] for j in range(n))
            if other.requires_grad:
                for p in range(k):
                    for j in range(n):
                        other.grad[p*n+j] += sum(a[i][p]*out.grad[i*n+j] for i in range(m))
        out._backward = back
        return out

    def relu(self) -> "Tensor":
        out = Tensor([max(0.0,x) for x in self.data], self.shape, self.requires_grad, (self,), "relu")
        out._backward = lambda: [self.grad.__setitem__(i, self.grad[i] + (g if self.data[i] > 0 else 0.0)) for i,g in enumerate(out.grad)] if self.requires_grad else None
        return out

    def gelu(self) -> "Tensor":
        c = math.sqrt(2.0 / math.pi)
        vals = [0.5*x*(1+math.tanh(c*(x+0.044715*x**3))) for x in self.data]
        out = Tensor(vals, self.shape, self.requires_grad, (self,), "gelu")
        def back():
            if not self.requires_grad: return
            for i,x in enumerate(self.data):
                u=c*(x+0.044715*x**3); t=math.tanh(u)
                der=0.5*(1+t)+0.5*x*(1-t*t)*c*(1+3*0.044715*x*x)
                self.grad[i] += out.grad[i]*der
        out._backward=back
        return out

    def softmax(self) -> "Tensor":
        if len(self.shape) != 1: raise ValueError("softmax currently expects a vector")
        m=max(self.data); ex=[math.exp(x-m) for x in self.data]; z=sum(ex)
        probs=[x/z for x in ex]
        out=Tensor(probs,self.shape,self.requires_grad,(self,),"softmax")
        def back():
            if self.requires_grad:
                dot=sum(g*p for g,p in zip(out.grad,probs))
                for i,p in enumerate(probs): self.grad[i] += p*(out.grad[i]-dot)
        out._backward=back
        return out

    def layer_norm(self, eps: float = 1e-5) -> "Tensor":
        if len(self.shape) != 1: raise ValueError("layer_norm currently expects a vector")
        mean=sum(self.data)/len(self.data); var=sum((x-mean)**2 for x in self.data)/len(self.data)
        inv=1.0/math.sqrt(var+eps); norm=[(x-mean)*inv for x in self.data]
        out=Tensor(norm,self.shape,self.requires_grad,(self,),"layer_norm")
        def back():
            if not self.requires_grad: return
            n=len(norm); s1=sum(out.grad); s2=sum(g*x for g,x in zip(out.grad,norm))
            for i in range(n): self.grad[i] += inv*(out.grad[i]-s1/n-norm[i]*s2/n)
        out._backward=back
        return out

    def backward(self, gradient: Sequence[float] | None = None) -> None:
        if not self.requires_grad: raise ValueError("tensor does not require gradients")
        if gradient is None:
            if len(self.data) != 1: raise ValueError("supply gradient for non-scalar output")
            gradient=[1.0]
        if len(gradient) != len(self.data): raise ValueError("gradient shape mismatch")
        topo=[]; seen=set()
        def visit(node):
            if id(node) in seen: return
            seen.add(id(node))
            for p in node._prev: visit(p)
            topo.append(node)
        visit(self)
        self.grad=[float(x) for x in gradient]
        for node in reversed(topo): node._backward()

    def zero_grad(self): self.grad=[0.0]*len(self.grad)
    def __repr__(self): return f"Tensor(shape={self.shape}, data={self.data!r})"

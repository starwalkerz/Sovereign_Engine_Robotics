import math
from sovereign_transformer.core.tensor import Tensor

def test_autograd_gradient_matches_finite_difference():
    x=Tensor([0.3,-0.7,1.2],(3,),True)
    y=((x*x).gelu()).data
    out=(x*x).gelu()
    out.backward([1.0,1.0,1.0])
    def f(values): return sum(0.5*v*(1+math.tanh(math.sqrt(2/math.pi)*(v+0.044715*v**3))) for v in [z*z for z in values])
    eps=1e-6
    for i in range(3):
        plus=[.3,-.7,1.2]; minus=plus.copy(); plus[i]+=eps; minus[i]-=eps
        numeric=(f(plus)-f(minus))/(2*eps)
        assert abs(x.grad[i]-numeric)<1e-5

def test_matrix_multiplication_gradients():
    a=Tensor.from_rows([[1,2],[3,4]],True); b=Tensor.from_rows([[2],[1]],True)
    out=a.matmul(b); out.backward([1,1])
    assert a.grad == [2,1,2,1]
    assert b.grad == [4,6]

def test_softmax_sums_to_one_and_gradient():
    x=Tensor([1,2,3],(3,),True); y=x.softmax(); assert abs(sum(y.data)-1)<1e-12
    y.backward([1,0,0]); assert all(math.isfinite(v) for v in x.grad)

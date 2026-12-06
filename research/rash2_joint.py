"""Exact joint-order budget for orthonormal additive regression (weak inequalities)."""
import itertools, math
import numpy as np
from scipy.optimize import minimize

def isotonic_decreasing(x):
    blocks=[]
    for v in x:
        blocks.append([float(v),1])
        while len(blocks)>1 and blocks[-2][0]/blocks[-2][1]<blocks[-1][0]/blocks[-1][1]:
            b,n=blocks.pop();blocks[-1][0]+=b;blocks[-1][1]+=n
    return np.repeat([s/n for s,n in blocks],[n for s,n in blocks])

def cost(a,order):
    x=np.abs(np.asarray(a))[list(order)];z=isotonic_decreasing(x)
    return float(np.sum((x-z)**2))

def main():
    rng=np.random.default_rng(9202);errors=[]
    for _ in range(64):
        d=int(rng.integers(3,9));a=rng.normal(size=d);p=rng.permutation(d);x=np.abs(a[p]);v=cost(a,p)
        r=minimize(lambda z: np.sum((z-x)**2),x0=np.full(d,x.mean()),jac=lambda z:2*(z-x),bounds=[(0,None)]*d,constraints=[{'type':'ineq','fun':lambda z:z[:-1]-z[1:]}],method='SLSQP',options={'ftol':1e-12,'maxiter':200})
        assert r.success, r.message
        errors.append(abs(v-r.fun))
    assert max(errors)<1e-8
    print('QP checks',len(errors),'max_error',max(errors))
    a=np.arange(4,0,-1);eps=4.75
    allp=list(itertools.permutations(range(4)));allowed=[p for p in allp if cost(a,p)<eps]
    assert all(any(p.index(i)<p.index(j) for p in allowed) for i in range(4) for j in range(4) if i!=j)
    assert cost(a,(3,2,1,0))==5
    print('d4',len(allowed),len(allp),'reverse cost',cost(a,(3,2,1,0)))
    for m in (2,4,8,12):
        a=np.ravel([[4*(m-j)+1,4*(m-j)] for j in range(m)]);eps=.75;cnt=0
        for s in itertools.product((0,1),repeat=m):
            p=[2*j+(s[j]^k) for j in range(m) for k in (0,1)]
            c=cost(a,p);assert abs(c-.5*sum(s))<1e-10
            cnt+=c<eps
        assert cnt==m+1
        # Cross-block inversion costs at least gap^2/2 >= 4.5 > epsilon.
        assert min((a[2*j+1]-a[2*j+2])**2/2 for j in range(m-1))>eps
        print('blocks',m,'extensions',2**m,'realizable',cnt,'fraction',cnt/2**m)
    print('PASS')
if __name__=='__main__':main()

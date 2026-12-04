"""Exact finite-prior one-step predictive-update importance identity; no TFM."""
import numpy as np
from scipy.special import logsumexp, roots_hermitenorm
from itertools import combinations, product
D,N=6,8
SUP=[s for k in (2,3) for s in combinations(range(D),k)]
INC=np.array([[i in s for i in range(D)] for s in SUP],float)
LP=np.log([.5/sum(len(z)==len(s) for z in SUP) for s in SUP])
A=np.array(list(product([-1.,1.],repeat=D)))
F=np.column_stack([np.prod(A[:,s],axis=1) for s in SUP])
G=np.concatenate([F,-F],axis=1)
FLIP=np.array([[j^(1<<(D-1-i)) for i in range(D)] for j in range(len(A))])
assert np.all(A[FLIP[np.arange(len(A)),0],0]==-A[:,0])

def trial(rng):
    idx=rng.integers(0,len(A),N);k=rng.choice([2,3]);s=tuple(sorted(rng.choice(D,k,replace=False)));h=SUP.index(s)
    y=rng.choice([-1,1])*F[idx,h]+rng.normal(size=N)
    t=F[idx].T@y; l=np.r_[LP+t,LP-t]-np.log(2); w=np.exp(l-logsumexp(l));mass=w[:len(SUP)]+w[len(SUP):]
    B=.5*mass@INC; P=.5*(w[:len(SUP)]-w[len(SUP):])**2@INC
    return w,B,P

def update(w,q):
    z,g=roots_hermitenorm(q);g=g/np.sqrt(2*np.pi)
    yy=np.r_[z+1,z-1];logw=np.log(w)
    out=np.zeros((len(A),D));mu=G@w
    for i,row in enumerate(G):
        pp=w[row>0].sum();pr=np.r_[pp*g,(1-pp)*g]
        lw=logw[None,:]+yy[:,None]*row[None,:];post=np.exp(lw-logsumexp(lw,axis=1,keepdims=True))
        m0=post@row;mb=post@G[FLIP[i]].T
        # For sign-flips J_i=1/2 E[m(a)(m(a)-m(b))], then divide by 2.
        out[i]=((pr*yy)[:,None]*(m0[:,None]-mb)).sum(0)/4
    return out.mean(0)

def main():
    rng=np.random.default_rng(7901);errs=[];conv=[];gaps=[];means=[]
    for _ in range(16):
        w,B,P=trial(rng);u=update(w,96);v=update(w,192)
        errs.append(np.max(np.abs(v-B)));conv.append(np.max(np.abs(v-u)));gaps.append(np.mean(B-P));means.append([B.sum(),P.sum(),v.sum()])
    print('tasks',len(errs),'max absolute error',max(errs),'quadrature convergence max',max(conv),'mean score gap',np.mean(gaps),'score sums',np.mean(means,axis=0).tolist())
    assert max(errs)<1e-7
if __name__=='__main__':main()

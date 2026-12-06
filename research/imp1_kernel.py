"""Exact raw posterior importance under order-isotropic Gaussian Walsh prior."""
import math,time
from itertools import combinations
import numpy as np
from scipy.linalg import cho_factor,cho_solve

def dual(x,y,weights,noise=1.):
    n,d=x.shape;k=len(weights);v=np.array([w/math.comb(d,j) for j,w in enumerate(weights,1)])
    e=np.zeros((k+1,n,n));e[0]=1
    for a in x.T:
        q=np.outer(a,a)
        for j in range(k,0,-1):e[j]+=q*e[j-1]
    K=np.einsum('k,kij->ij',v,e[1:]);C=K+noise*np.eye(n)
    fac=cho_factor(C);inv=cho_solve(fac,np.eye(n));alpha=cho_solve(fac,y)
    H=np.outer(alpha,alpha)-inv
    prior=sum(math.comb(d-1,j-1)*v[j-1] for j in range(1,k+1))
    out=[]
    for a in x.T:
        q=np.outer(a,a);ex=np.ones((n,n));L=v[0]**2*q
        for j in range(1,k):
            ex=e[j]-q*ex
            L+=v[j]**2*q*ex
        out.append(prior+np.sum(H*L))
    return np.array(out),C

def explicit(x,y,weights,noise=1.):
    n,d=x.shape;S=[s for j in range(1,len(weights)+1) for s in combinations(range(d),j)]
    F=np.column_stack([np.prod(x[:,s],axis=1) for s in S]);v=np.array([weights[len(s)-1]/math.comb(d,len(s)) for s in S]);A=F*v
    C=A@F.T+noise*np.eye(n);fac=cho_factor(C);m=A.T@cho_solve(fac,y);diag=v-(A*cho_solve(fac,A)).sum(0)
    J=np.array([sum((m*m+diag)[j] for j,s in enumerate(S) if i in s) for i in range(d)])
    return J,C

def main():
    rng=np.random.default_rng(8101);err=[];ke=[];per=[]
    for d,k in [(8,3),(12,4),(16,4)]:
        for _ in range(8):
            x=rng.choice([-1.,1.],(32,d));y=rng.normal(size=32);w=rng.dirichlet(np.ones(k));a,c=dual(x,y,w);b,f=explicit(x,y,w);q=rng.permutation(d);z,_=dual(x[:,q],y,w)
            err.append(max(abs(a-b)));ke.append(np.max(abs(c-f)));per.append(max(abs(z[np.argsort(q)]-a)))
    print('CHECK',len(err),max(err),max(ke),max(per));assert max(err)<1e-10 and max(ke)<1e-10 and max(per)<1e-10
    for d,n,k in [(64,64,4),(256,64,4),(1024,64,4),(1024,128,4)]:
        x=rng.choice([-1.,1.],(n,d));y=rng.normal(size=n);w=np.ones(k)/k;ts=[]
        for _ in range(3):
            t=time.perf_counter();s,c=dual(x,y,w);ts.append(time.perf_counter()-t)
        print('BENCH',d,n,k,sum(math.comb(d,j) for j in range(1,k+1)),float(np.median(ts)),float(s.min()),float(s.sum()))
if __name__=='__main__':main()

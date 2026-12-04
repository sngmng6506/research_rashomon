"""GOR-6 population-only Gaussian chaos arithmetic check.
Run: OPENBLAS_NUM_THREADS=1 python research/gor6_chaos_check.py
No observed-label estimator or neural training.
"""
import numpy as np
from itertools import product
from math import comb
rng=np.random.default_rng(6606)
rows=[]; violations=0; max_quad=0.; max_ident=0.
for d in (8,32,128):
    r=3
    for rep in range(20):
        B=np.linalg.qr(rng.normal(size=(d,r)))[0]
        ts=[]
        for k in range(1,6):
            inds=list(product(range(r),repeat=k)); by={}
            T=np.zeros((r,)*k)
            for idx in inds:
                key=tuple(sorted(idx))
                if key not in by: by[key]=rng.normal()
                T[idx]=by[key]
            T*=np.sqrt((.6**(k-1)))/np.linalg.norm(T)
            ts.append(T)
        A=np.zeros(d); U=np.zeros(d); V=np.zeros(d); K=2; UK=np.zeros(d); JK=np.zeros(d); VK=np.zeros(d)
        for k,T in enumerate(ts,1):
            for i,b in enumerate(B):
                z=T; ds=[]
                for j in range(1,k+1):
                    z=np.tensordot(b,z,axes=(0,0)); ds.append(comb(k,j)*np.sum(z*z))
                exact=sum((-1)**j*v for j,v in enumerate(ds))
                A[i]+=exact; U[i]+=ds[0]; V[i]+=ds[1] if k>=2 else 0.
                if k<=K:
                    UK[i]+=ds[0]; JK[i]+=exact; VK[i]+=ds[1] if k>=2 else 0.
                if k==2: max_quad=max(max_quad,abs(exact-(2*np.linalg.norm(T@b)**2-(b@T@b)**2)))
                C=np.eye(r)-np.outer(b,b); z2=T.copy()
                for axis in range(k): z2=np.moveaxis(np.tensordot(C,z2,axes=(1,axis)),0,axis)
                max_ident=max(max_ident,abs(exact-(np.sum(T*T)-np.sum(T*z2))))
        H2=sum(k*(k-1)*np.sum(T*T) for k,T in enumerate(ts,1)); q=np.sum(B*B,axis=1)
        lo=np.maximum(0,UK-VK); hi=UK+q*H2/K
        tail_hi=JK+q*H2/K
        violations+=np.sum((A<U-V-1e-12)|(A>U+1e-12)|(A<lo-1e-12)|(A>hi+1e-12)|(A>tail_hi+1e-12)|(A<JK-1e-12))
        i,j=np.triu_indices(d,1); truth=np.sign(A[i]-A[j])
        def acc(s): return np.mean(np.sign(s[i]-s[j])==truth)
        def cov(l,u):return np.mean((l[i]>u[j])|(l[j]>u[i]))
        rows.append((d,acc(q),acc(U),cov(np.maximum(0,U-V),U),cov(JK,tail_hi),np.max(V),np.max(q)))
for d in (8,32,128): print(d,np.mean([x[1:] for x in rows if x[0]==d],axis=0))
print('populations',len(rows),'pair count',sum(20*comb(d,2) for d in (8,32,128)),'violations',violations,'max identity error',max_ident,'quadratic error',max_quad)

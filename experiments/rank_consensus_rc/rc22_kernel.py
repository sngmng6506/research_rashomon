import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np, time,json
from scipy.linalg import solve
from itertools import combinations
from pathlib import Path
from rc5_oracle import oracle_radius

def elems(s,p): return (s,(s*s-p)/2,(s*s*s-(3*p-2)*s)/6)
def kernel(X): return sum(elems(X@X.T,X.shape[1]))
def target_energy(X,alpha,i,j):
 z=X@X.T-np.outer(X[:,i],X[:,i])-np.outer(X[:,j],X[:,j]); d=X.shape[1]-2
 v=alpha*X[:,i]
 return np.maximum(0,[v@v if False else v.sum()**2,v@(z@v),v@(((z*z-d)/2)@v)])
def features(X,sets): return np.concatenate([np.prod(X[:,s],axis=2) for s in sets],axis=1)
def run():
 rng=np.random.default_rng(2222); rows=[]; w=1/np.arange(1,4)**2
 for p in (20,50,100,200):
  for B in (256,1024):
   for rep in range(3):
    base=rng.choice([-1.,1.],(B//4,p)); xs=[base]
    for i in range(3):
     x=base.copy();x[:,i]*=-1;xs.append(x)
    X=np.concatenate(xs); u=rng.normal(size=p); v=X*u; s=v.sum(1); s2=(u*u).sum(); s3=(v**3).sum(1)
    y=s/np.sqrt(s2)*np.sqrt(.2)+(s*s-s2)/2/np.sqrt((s2*s2-(u**4).sum())/2)*np.sqrt(.3)+(s**3-3*s*s2+2*s3)/6/np.sqrt((s2**3-3*s2*(u**4).sum()+2*(u**6).sum())/6)*np.sqrt(.5)
    start=time.perf_counter(); K=kernel(X); alpha=solve(K+1e-3*np.eye(B),y,assume_a='pos'); E={(i,j):target_energy(X,alpha,i,j) for i in range(3) for j in range(3) if i!=j}; elapsed=time.perf_counter()-start
    row=dict(p=p,budget=B,rep=rep,kernel_s=elapsed,explicit_s=None,max_energy_difference=None,max_radius_difference=None)
    if p<=50:
     start=time.perf_counter(); sets=[np.array(list(combinations(range(p),k))) for k in (1,2,3)]; A=features(X,sets); aa=solve(A@A.T+1e-3*np.eye(B),y,assume_a='pos'); c=A.T@aa; ss=[tuple(s) for a in sets for s in a]; ee={(i,j):np.array([sum(v*v for v,S in zip(c,ss) if len(S)==k and i in S and j not in S) for k in (1,2,3)]) for i,j in E}; row['explicit_s']=time.perf_counter()-start; row['max_energy_difference']=max(float(np.max(abs(E[k]-ee[k]))) for k in E); row['max_radius_difference']=max(abs(oracle_radius(np.sqrt(E[i,j]),np.sqrt(E[j,i]),w)-oracle_radius(np.sqrt(ee[i,j]),np.sqrt(ee[j,i]),w)) for i,j in E)
    rows.append(row); print(row,flush=True)
 Path(__file__).with_name('rc22_results.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__': run()

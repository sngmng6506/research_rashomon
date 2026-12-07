import numpy as np,json
from itertools import product,combinations
from rc5_oracle import generate,oracle_radius
from scipy.linalg import solve
p=8;q=3; pairs=np.array(list(combinations(range(p),2))); grid=np.array(list(product([-1,1],repeat=p))); rng=np.random.default_rng(20261207)
_,_,_,_,M,k=generate(p,q,rng,'dense'); F=np.prod(np.where(M.T[None,:,:],grid[:,None,:],1),axis=2).astype(float); w=1/np.arange(1,q+1)**2
C=(M[pairs[:,0]].astype(float)-M[pairs[:,1]].astype(float))/k**2
P=np.stack([M[pairs[:,0]]&~M[pairs[:,1]]&(k==j) for j in range(1,q+1)],1).astype(float); Q=np.stack([M[pairs[:,1]]&~M[pairs[:,0]]&(k==j) for j in range(1,q+1)],1).astype(float)
def labels(v):
 a=np.sqrt(P@v);b=np.sqrt(Q@v);return np.array([1 if oracle_radius(x,y,w)>.02 else -1 if oracle_radius(y,x,w)>.02 else 0 for x,y in zip(a,b)])
def fit(idx,y):
 X=F[idx]; H=X.T@X+np.eye(F.shape[1]); inv=solve(H,np.eye(len(H)),assume_a='pos'); return inv@X.T@y[idx],inv
def path(y,initial,method,rr):
 idx=list(initial); outputs={}
 while len(idx)<=128:
  b,V=fit(idx,y)
  if len(idx) in (64,128): outputs[len(idx)]=b
  if len(idx)==128:break
  cand=np.setdiff1d(np.arange(len(F)),idx); U=F[cand]@V; lev=np.sum(U*F[cand],axis=1)
  if method=='random': chosen=rr.choice(cand,16,replace=False)
  else:
   # Sequential covariance updates; mean frozen for each 16-query batch.
   grad=2*C*b; margin=C@(b*b); var=np.einsum('ij,jk,ik->i',grad,V,grad); weights=1/(margin**2+var+0.0025)
   chosen=[]
   for _ in range(16):
    U=F[cand]@V; lev=np.sum(U*F[cand],axis=1)
    score=lev if method=='leverage' else ((U@grad.T)**2@weights)/(1+lev)+.05*lev
    z=np.argmax(score); x=cand[z]; u=U[z];V=V-np.outer(u,u)/(1+lev[z]);chosen.append(x);cand=np.delete(cand,z)
  idx.extend(chosen)
 return outputs
rows=[]
for mode in ['mixed','high']:
 for task in range(40):
  J,A,B,v,_,_=generate(p,q,rng,mode); beta=np.sqrt(v)*rng.choice([-1,1],len(v));y=F@beta; truth=C@v; lab=labels(v);initial=rng.choice(256,32,replace=False)
  for method in ['random','leverage','contrast']:
   for n,b in path(y,initial,method,rng).items():
    est=C@(b*b); pred=labels(b*b); issued=pred!=0
    rows.append(dict(mode=mode,task=task,method=method,n=n,correct=int(np.sum(np.sign(est)==np.sign(truth))),mae=float(np.mean(abs(est-truth))),consensus=int(np.sum(pred==lab)),issued=int(issued.sum()),false=int(np.sum(issued&(pred!=lab)))))
  assert np.max(abs(F.T@y/256-beta))<1e-12
 print(mode,flush=True)
summary={}
for mode in ['mixed','high']:
 for n in [64,128]:
  for method in ['random','leverage','contrast']:
   r=[x for x in rows if x['mode']==mode and x['n']==n and x['method']==method];N=len(r)*len(pairs);issued=sum(x['issued'] for x in r)
   summary[f'{mode}/{n}/{method}']=dict(rank=sum(x['correct'] for x in r)/N,mae=np.mean([x['mae'] for x in r]),consensus=sum(x['consensus'] for x in r)/N,coverage=issued/N,false=sum(x['false'] for x in r)/issued if issued else None)
open('/mnt/data/rc6_active_results.json','w').write(json.dumps(dict(summary=summary,rows=rows),indent=2));print(json.dumps(summary,indent=2))

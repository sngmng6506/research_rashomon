import numpy as np, json
from itertools import combinations
from scipy.special import roots_jacobi
# Sparse degree-3 polynomial; same shared-mask queries for both estimators.
# Quadrature for integral with weight -log(t), using exact first three moments.
# 3 fixed interior nodes, weights match moments 1,1/4,1/9.
t=np.array([.05,.35,.8]); w=np.linalg.solve(np.array([t**k for k in range(3)]),[1,1/4,1/9]); assert np.all(w>0)
rng=np.random.default_rng(712); out=[]
for p in [20,50,100]:
 for budget in [512,2048,8192]:
  for rep in range(24):
   sets=[rng.choice(p,k,replace=False) for k in rng.integers(1,4,80)]
   # merge duplicates
   co={}
   for s,b in zip(sets,rng.normal(size=80)):
    key=tuple(sorted(s));co[key]=co.get(key,0)+b
   sets=list(co); b=np.array(list(co.values()));b/=np.linalg.norm(b)
   J=np.zeros(p)
   for s,c in zip(sets,b): J[list(s)]+=c*c/len(s)**2
   n=budget//2; idx=rng.choice(3,n,p=w); tt=t[idx,None];x=rng.choice([-1,1],(n,p)); m=rng.random((n,p))<tt; y=np.where(m,x,rng.choice([-1,1],(n,p)))
   def f(x):
    v=np.zeros(len(x))
    for s,c in zip(sets,b):v+=c*np.prod(x[:,s],axis=1)
    return v
   prod=f(x)*f(y); score=(m-tt)/(tt*(1-tt)); est=(prod[:,None]*score).mean(0)
   # control variate with known E(score)=0; independent cross-fit
   half=n//2; cv=np.concatenate([prod[:half]-prod[half:].mean(),prod[half:]-prod[:half].mean()]); estcv=(cv[:,None]*score).mean(0)
   i,j=np.triu_indices(p,1); truth=J[i]-J[j]; ok=abs(truth)>1e-12
   for name,a in [('direct',est),('crossfit',estcv)]:
    out.append(dict(p=p,budget=budget,rep=rep,method=name,mae=float(np.mean(abs(a-J))),accuracy=float(np.mean(np.sign((a[i]-a[j])[ok])==np.sign(truth[ok])))))
summary=[]
for p in [20,50,100]:
 for budget in [512,2048,8192]:
  for method in ['direct','crossfit']:
   rows=[r for r in out if (r['p'],r['budget'],r['method'])==(p,budget,method)];summary.append(dict(p=p,budget=budget,method=method,mae=np.mean([r['mae'] for r in rows]),accuracy=np.mean([r['accuracy'] for r in rows])))
print(w);print(json.dumps(summary,indent=1));json.dump(dict(nodes=t.tolist(),weights=w.tolist(),summary=summary,raw=out),open('/mnt/data/rc7_direct_results.json','w'),indent=2)

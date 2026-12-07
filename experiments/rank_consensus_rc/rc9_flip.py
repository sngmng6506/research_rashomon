import numpy as np,json
from pathlib import Path
rng=np.random.default_rng(909)
t=np.array([.05,.35,.8]); w=np.linalg.solve(np.array([t**k for k in range(3)]),[1,1/4,1/9])
rows=[]
for p in [20,50,100]:
 for budget in [2048,8192]:
  for rep in range(20):
   co={}
   for _ in range(80):
    s=tuple(sorted(rng.choice(p,rng.choice([1,2,3],p=[.05,.15,.8]),replace=False)));co[s]=co.get(s,0)+rng.normal()
   ss=list(co); b=np.array(list(co.values()));b/=np.linalg.norm(b)
   J=np.zeros(p)
   for s,c in zip(ss,b):J[list(s)]+=c*c/len(s)**2
   def f(x):
    out=np.zeros(len(x))
    for s,c in zip(ss,b):out+=c*np.prod(x[:,s],axis=1)
    return out
   def pair(n):
    tt=t[rng.choice(3,n,p=w)][:,None];x=rng.choice([-1,1],(n,p));m=rng.random((n,p))<tt;y=np.where(m,x,rng.choice([-1,1],(n,p)));return x,y,m,tt
   x,y,m,tt=pair(budget//2); est=(f(x)[:,None]*f(y)[:,None]*(m-tt)/(tt*(1-tt))).mean(0)
   n=budget//(2*(p+1));x,y,_,_=pair(n)
   def derivatives(x):
    base=f(x);a=np.empty_like(x,dtype=float)
    for i in range(p):
     xx=x.copy();xx[:,i]*=-1;a[:,i]=(base-f(xx))*x[:,i]/2
    return a
   dx=derivatives(x);dy=derivatives(y);flip=(dx*dy).mean(0)
   n2=budget//(p+1); total=(derivatives(rng.choice([-1,1],(n2,p)))**2).mean(0)
   i,j=np.triu_indices(p,1);truth=J[i]-J[j];ok=abs(truth)>1e-12
   for name,a,cost in [('direct',est,budget),('flip',flip,2*n*(p+1)),('total_rank',total,n2*(p+1))]:
    pred=np.sign(a[i]-a[j]); acc=np.mean((pred[ok]==np.sign(truth[ok]))+.5*(pred[ok]==0));rows.append(dict(p=p,budget=budget,rep=rep,method=name,queries=cost,accuracy=float(acc),mae=None if name=='total_rank' else float(np.mean(abs(a-J)))))
summary=[]
for p in [20,50,100]:
 for budget in [2048,8192]:
  for method in ['direct','flip','total_rank']:
   r=[a for a in rows if (a['p'],a['budget'],a['method'])==(p,budget,method)];summary.append(dict(p=p,budget=budget,method=method,accuracy=np.mean([a['accuracy'] for a in r]),mae=None if method=='total_rank' else np.mean([a['mae'] for a in r])))
print(json.dumps(summary,indent=1));Path(__file__).with_name('rc9_results.json').write_text(json.dumps(dict(summary=summary,rows=rows),indent=2))

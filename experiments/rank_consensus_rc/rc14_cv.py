import numpy as np,json
from itertools import combinations
from pathlib import Path
from rc5_oracle import oracle_radius
rng=np.random.default_rng(1414)
rows=[]
def feat(x,terms):
 return np.stack([np.prod(x[:,s],axis=1) for s in terms],axis=1).astype(float)
def fit(x,d,terms):
 F=feat(x,terms); y=d-d.mean(); scores=np.abs(F.T@y); idx=np.argsort(scores)[-min(24,len(terms),len(x)//4):]; Z=F[:,idx]; Z=Z-Z.mean(0); c=np.linalg.solve(Z.T@Z+2*np.eye(len(idx)),Z.T@y);return [terms[i] for i in idx],c
def estimate(x,d,terms):
 n=len(d); m=n//2; ts,c=fit(x[:m],d[:m],terms); pred=feat(x[m:],ts)@c; a=d[m::2];b=d[m+1::2]; g=(pred[::2]-pred[1::2])**2/2; W=(a-b)**2/2; return float(np.mean(W-g)+c@c),float(np.mean(d[m:]-pred)),float(np.var(W-g)/(np.var(W)+1e-30))
for p in [20,50]:
 for mode,prob in [('mixed',[1/3]*3),('high',[.05,.15,.8])]:
  for rep in range(24):
   co={}
   for _ in range(80):
    s=tuple(sorted(rng.choice(p,rng.choice([1,2,3],p=prob),replace=False)));co[s]=co.get(s,0)+rng.normal()
   norm=np.linalg.norm(list(co.values()));co={s:c/norm for s,c in co.items()}
   i,j=rng.choice(p,2,replace=False); rest=[k for k in range(p) if k not in (i,j)]; terms1=[(k,) for k in rest];terms2=terms1+list(combinations(rest,2));x=rng.choice(np.array([-1,1],dtype=np.int8),(1024,p));ds=[];truth=[]
   for u,v in [(i,j),(j,i)]:
    d=np.zeros(len(x));a=np.zeros(3)
    for s,c in co.items():
     if u in s and v not in s:
      d+=c*np.prod(x[:,[k for k in s if k!=u]],axis=1);a[len(s)-1]+=c*c
    ds.append(d);truth.append(a)
   if np.mean(ds[0][:64]**2)<np.mean(ds[1][:64]**2):ds.reverse();truth.reverse()
   for n in [256,1024]:
    vals={k:[] for k in ['direct','linear_cv','quadratic_cv']}; ratios={k:[] for k in vals}
    for d,a in zip(ds,truth):
     d=d[:n]; R=a[1:].sum(); vals['direct'].append((d.mean()**2,np.mean((d[::2]-d[1::2])**2/2)));ratios['direct'].append(1.)
     for k,t in [('linear_cv',terms1),('quadratic_cv',terms2)]:
      r,mu,ratio=estimate(x[:n],d,t);vals[k].append((mu**2,max(0,r)));ratios[k].append(ratio)
    w=1/np.arange(1,4)**2;rho=oracle_radius(np.sqrt(truth[0]),np.sqrt(truth[1]),w)
    for k,ab in vals.items():
     a,b=ab; lo=oracle_radius(np.sqrt([a[0],0,a[1]]),np.sqrt([b[0],b[1],0]),w);hi=oracle_radius(np.sqrt([a[0],a[1],0]),np.sqrt([b[0],0,b[1]]),w);rows.append(dict(p=p,mode=mode,rep=rep,n=n,method=k,energy_mae=float(np.mean([abs(v[1]-t[1:].sum()) for v,t in zip(ab,truth)])),radius_error=abs((lo+hi)/2-rho),contains=bool(lo-1e-12<=rho<=hi+1e-12),ratio=float(np.mean(ratios[k]))))
summary=[]
for n in [256,1024]:
 for k in ['direct','linear_cv','quadratic_cv']:
  r=[a for a in rows if a['n']==n and a['method']==k];summary.append(dict(n=n,method=k,**{m:float(np.mean([a[m] for a in r])) for m in ['energy_mae','radius_error','contains','ratio']}))
Path(__file__).with_name('rc14_results.json').write_text(json.dumps(dict(summary=summary,rows=rows),indent=2));print(json.dumps(summary,indent=2))

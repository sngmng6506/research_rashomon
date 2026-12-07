import numpy as np,json
from scipy.stats import binom
from scipy.optimize import brentq
from itertools import combinations
from pathlib import Path
from rc5_oracle import oracle_radius
rng=np.random.default_rng(1616); w=1/np.arange(1,4)**2
# A median block mean of residual squares, variance <=80 mean^2.
# one-sided upper CI, union over two directions; exact binomial tail.
def fit(F,y):
 yc=y-y.mean(); ids=np.argsort(abs(F.T@yc))[-min(24,F.shape[1]):];Z=F[:,ids];zm=Z.mean(0);c=np.linalg.solve((Z-zm).T@(Z-zm)+2*np.eye(len(ids)),(Z-zm).T@yc);return ids,c,y.mean()-zm@c
# precompute tuning constants independent of data
from functools import lru_cache
@lru_cache(None)
def tuning(n,alpha=.025):
 best=None
 for k in range(1,102,2):
  m=n//k
  if not m:continue
  prob=brentq(lambda p:binom.sf(k//2,k,p)-alpha,1e-12,.5);r=np.sqrt(80*(1-prob)/(m*prob))
  if r<1 and (best is None or r<best[0]):best=(r,k,m)
 return best
def bound(y):
 z=tuning(len(y))
 if z is None:return np.inf
 r,k,m=z;return float(np.median(y[:k*m].reshape(k,m).mean(1))/(1-r))
@lru_cache(None)
def tune_two(n,C,alpha):
 best=None
 for k in range(1,102,2):
  m=n//k
  if not m:continue
  prob=brentq(lambda p:binom.sf(k//2,k,p)-alpha,1e-12,.5)
  r=np.sqrt(C/(m*prob))
  if r<1 and (best is None or r<best[0]):best=(r,k,m)
 return best
def interval(y,C,alpha):
 z=tune_two(len(y),C,alpha)
 if z is None:return 0.,np.inf
 r,k,m=z;v=np.median(y[:k*m].reshape(k,m).mean(1));return v/(1+r),v/(1-r)
def parity_ci(odd,even):
 alpha=.05/6
 l2,u2=interval(odd**2,8,alpha)
 l3,u3=interval((even[::2]-even[1::2])**2/2,41,alpha)
 rad=np.sqrt(u3/(len(even)*alpha));mu=abs(even.mean());l1=max(0,mu-rad)**2;u1=(mu+rad)**2
 return np.array([l1,l2,l3]),np.array([u1,u2,u3])
rows=[]
for p in [20,50]:
 for mode,prob in [('mixed',[1/3]*3),('high',[.05,.15,.8])]:
  for rep in range(12):
   r=p-2; terms=np.array(list(combinations(range(r),2))); co={}
   for _ in range(80):
    s=tuple(sorted(rng.choice(p,rng.choice([1,2,3],p=prob),replace=False)));co[s]=co.get(s,0)+rng.normal()
   norm=np.linalg.norm(list(co.values()));co={s:c/norm for s,c in co.items()};i,j=rng.choice(p,2,replace=False);rest=[k for k in range(p) if k not in (i,j)]; x=rng.choice([-1.,1.],(16384,r)); xt=x[:256]; F=np.column_stack([xt,xt[:,terms[:,0]]*xt[:,terms[:,1]]]); data=[]; truth=[]; fits=[]; odds=[]; evens=[]
   for u,v in [(i,j),(j,i)]:
    a=np.zeros(3);d=np.zeros(len(x));odd=np.zeros(len(x))
    for s,c in co.items():
     if u in s and v not in s:
      a[len(s)-1]+=c*c;z=c*np.prod(x[:,[rest.index(t) for t in s if t!=u]],axis=1);d+=z
      if len(s)==2:odd+=z
    ids,c,inter=fit(F,d[:256]); pred=np.full(len(x),inter); est=np.array([inter**2,0.,0.]);
    for k,b in zip(ids,c):
     pred+=b*(x[:,k] if k<r else x[:,terms[k-r,0]]*x[:,terms[k-r,1]]);est[1 if k<r else 2]+=b*b
    data.append(d);truth.append(a);fits.append((est,pred));odds.append(odd);evens.append(d-odd)
   if np.mean(data[0][:32]**2)<np.mean(data[1][:32]**2):data.reverse();truth.reverse();fits.reverse();odds.reverse();evens.reverse()
   rho=oracle_radius(*np.sqrt(truth),w); pred_rho=oracle_radius(*np.sqrt([f[0] for f in fits]),w)
   for n in [1024,4096,16384]:
    # 4 queries per base for both directions, common training cost counted
    err=[bound((d[256:n]-f[1][256:n])**2) for d,f in zip(data,fits)];delta=np.sqrt(sum(err)); center=np.sqrt(pred_rho);lo=max(0,center-delta)**2;hi=(center+delta)**2
    # direct baseline: use full n observations, no training, exact same residual-bound rule with constant zero center; produces upper bound on distance (zero belongs to tie cone).
    direct_hi=sum(bound(d[:n]**2) for d in data)
    # 8 calls per parity base, hence half as many bases at same total budget.
    (al,au),(bl,bu)=[parity_ci(o[:n//2],e[:n//2]) for o,e in zip(odds,evens)]
    pl=oracle_radius(np.sqrt(al),np.sqrt(bu),w) if np.all(np.isfinite(bu)) else 0.
    ph=oracle_radius(np.sqrt(au),np.sqrt(bl),w) if np.all(np.isfinite(au)) else np.inf
    for method,l,h in [('local',lo,hi),('zero_center',0,direct_hi),('parity_direct',pl,ph)]:
     decision=1 if l>.002 else -1 if h<.002 else 0;rows.append(dict(p=p,mode=mode,rep=rep,n=n,method=method,rho=rho,lo=l,hi=h,decision=decision,correct=decision==0 or (decision==1)==(rho>.002),covered=l-1e-12<=rho<=h+1e-12))
summary=[]
for n in [1024,4096,16384]:
 for method in ['local','zero_center','parity_direct']:
  z=[r for r in rows if r['n']==n and r['method']==method];summary.append(dict(n=n,method=method,certified=sum(r['decision']!=0 for r in z),wrong=sum(not r['correct'] for r in z),covered=sum(r['covered'] for r in z),finite=sum(np.isfinite(r['hi']) for r in z)))
print(summary);print([(n,tuning(n-256)) for n in [1024,4096,16384]])
# JSON null for unbounded
for row in rows:
 if not np.isfinite(row['hi']):row['hi']=None
Path(__file__).with_name('rc16_results.json').write_text(json.dumps(dict(summary=summary,rows=rows),indent=2,default=lambda x:x.item()))

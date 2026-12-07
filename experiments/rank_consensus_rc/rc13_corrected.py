import numpy as np,json
from scipy.stats import binom
from scipy.optimize import brentq
from itertools import combinations
from pathlib import Path
from rc5_oracle import oracle_radius
rng=np.random.default_rng(1313); w=1/np.arange(1,4)**2; eps=.002; alpha=.05; K=8
# each of two directions: two MoM residual tails, one Chernoff tail, two mean tails
# union over budgets as well
budgets=[8192,32768,131072]; delta=alpha/(10*K*len(budgets))
from functools import lru_cache
@lru_cache(None)
def tuning(n):
    opts=[]
    for k in range(1, min(n,41)+1,2):
        m=n//k; p=brentq(lambda p:binom.sf(k//2,k,p)-delta,1e-15,.5)
        opts.append((np.sqrt((1-p)/(m*p)),k,m))
    return min(opts)
def mom(x,k,m):return np.median(x[:k*m].reshape(k,m).mean(1))
def ci(d):
    n=len(d); v=(d[::2]-d[1::2])**2/2; c,k,m=tuning(len(v)); z=mom(v,k,m); r=np.sqrt(41)*c
    rl=z/(1+r)
    # lower-tail Chernoff for nonnegative W, E W² <=42 R²
    t=np.sqrt(84*np.log(1/delta)/len(v)); ru=v.mean()/(1-t) if t<1 else np.inf
    if r<1:ru=min(ru,z/(1-r))
    if not np.isfinite(ru):return None
    ru=max(rl,ru) # disjoint intervals on failure event; widen rather than assert
    c,k,m=tuning(n); mu=mom(d,k,m); e=c*np.sqrt(ru); l,u=mu-e,mu+e
    return [0 if l<=0<=u else min(l*l,u*u),max(l*l,u*u),rl,ru]
def rad(a,b):return oracle_radius(np.sqrt(np.maximum(a,0)),np.sqrt(np.maximum(b,0)),w)
def bounds(a,b):
    if a is None or b is None:return 0.,float('inf')
    return rad([a[0],0,a[2]],[b[1],b[3],0]),rad([a[1],a[3],0],[b[0],0,b[2]])
def eb(d,B):
    def inter(x,lo,hi):
        l=np.log(4/delta); r=np.sqrt(2*x.var(ddof=1)*l/len(x))+7*(hi-lo)*l/(3*(len(x)-1));return max(lo,x.mean()-r),min(hi,x.mean()+r)
    l,u=inter(d,-B,B); al=0 if l<=0<=u else min(l*l,u*u); au=max(l*l,u*u); tl,tu=inter(d*d,0,B*B);return [al,au,max(0,tl-au),max(0,tu-al)]
def exact(a):return [a[0],a[0],sum(a[1:]),sum(a[1:])]
rows=[]
for p in [20,50]:
 for mode,prob in [('mixed',[1/3]*3),('high',[.05,.15,.8])]:
  for rep in range(4):
   co={}
   for _ in range(80):
    s=tuple(sorted(rng.choice(p,rng.choice([1,2,3],p=prob),replace=False)));co[s]=co.get(s,0)+rng.normal()
   norm=np.linalg.norm(list(co.values()));co={s:c/norm for s,c in co.items()}; B=sum(abs(c) for c in co.values())
   pairs=list(combinations(range(p),2))
   for ix in rng.choice(len(pairs),K,replace=False):
    i,j=pairs[ix]; x=rng.choice(np.array([-1,1],dtype=np.int8),(max(budgets)//4,p)); ds=[]; energies=[]; local=[]
    for u,v in [(i,j),(j,i)]:
     d=np.zeros(len(x)); a=np.zeros(3); l=0.
     for s,c in co.items():
      if u in s and v not in s:
       ss=[h for h in s if h!=u]; d+=c*np.prod(x[:,ss],axis=1); a[len(s)-1]+=c*c; l+=abs(c)
     ds.append(d); energies.append(a); local.append(l)
    # orientation fixed by pilot of 128 observations, included in simultaneous bounds
    if np.mean(ds[0][:128]**2)<np.mean(ds[1][:128]**2):ds.reverse();energies.reverse();local.reverse()
    a,b=energies; truth=rad(a,b)
    for budget in budgets:
     d,e=[z[:budget//4] for z in ds]
     for name,ac,bc in [('oracle_partial',exact(a),exact(b)),('global',eb(d,B),eb(e,B)),('local_oracle',eb(d,local[0]),eb(e,local[1])),('mom',ci(d),ci(e))]:
      l,u=bounds(ac,bc); pred=1 if l>eps else -1 if u<eps else 0
      rows.append(dict(p=p,mode=mode,rep=rep,pair=int(ix),budget=budget,method=name,covered=bool(l-1e-10<=truth<=u+1e-10),issued=bool(pred),wrong=bool(pred and pred!=(1 if truth>eps else -1)),width=float(u-l) if np.isfinite(u) else None))
summary=[]
for budget in budgets:
 for method in ['oracle_partial','global','local_oracle','mom']:
  r=[z for z in rows if z['budget']==budget and z['method']==method]; widths=[z['width'] for z in r if z['width'] is not None];summary.append(dict(budget=budget,method=method,n=len(r),issued=sum(z['issued'] for z in r),wrong=sum(z['wrong'] for z in r),covered=sum(z['covered'] for z in r),finite=len(widths),width=np.mean(widths).item() if widths else None))
Path(__file__).with_name('rc13_corrected_results.json').write_text(json.dumps(dict(delta=delta,summary=summary,rows=rows),indent=2)); print(json.dumps(summary,indent=2))

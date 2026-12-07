import numpy as np,json
from pathlib import Path
from itertools import combinations
from rc5_oracle import oracle_radius
rng=np.random.default_rng(1111); w=1/np.arange(1,4)**2; eps=.002; alpha=.05

def rad(a,b):return oracle_radius(np.sqrt(np.maximum(a,0)),np.sqrt(np.maximum(b,0)),w)
def bounds(a,b):
    # a,b = [first lower, first upper, residual lower, residual upper]
    return rad([a[0],0,a[2]],[b[1],b[3],0]),rad([a[1],a[3],0],[b[0],0,b[2]])
def interval(x,lo,hi,delta):
    n=len(x); l=np.log(4/delta); r=np.sqrt(2*x.var(ddof=1)*l/n)+7*(hi-lo)*l/(3*(n-1));return max(lo,x.mean()-r),min(hi,x.mean()+r)
def energy_ci(d,B,delta):
    l,u=interval(d,-B,B,delta); al=0 if l<=0<=u else min(l*l,u*u); au=max(l*l,u*u)
    tl,tu=interval(d*d,0,B*B,delta)
    return [al,au,max(0,tl-au),max(0,tu-al)]
def plug(d):
    a=d.mean()**2; r=max(0,(d*d).mean()-a);return [a,a,r,r]
def verdict(l,u):return 1 if l>eps else -1 if u<eps else 0
rows=[]
for p in (20,50):
 for mode,prob in [('mixed',[1/3]*3),('high',[.05,.15,.8])]:
  for rep in range(8):
   co={}
   for _ in range(80):
    s=tuple(sorted(rng.choice(p,rng.choice([1,2,3],p=prob),replace=False)));co[s]=co.get(s,0)+rng.normal()
   norm=np.linalg.norm(list(co.values()));co={s:c/norm for s,c in co.items()}; B=sum(abs(c) for c in co.values())
   pairs=list(combinations(range(p),2)); chosen=rng.choice(len(pairs),12,replace=False)
   def f(x):
    out=np.zeros(len(x))
    for s,c in co.items():out+=c*np.prod(x[:,s],axis=1)
    return out
   for ix in chosen:
    i,j=pairs[ix]; a=np.array([sum(c*c for s,c in co.items() if i in s and j not in s and len(s)==k) for k in (1,2,3)]);b=np.array([sum(c*c for s,c in co.items() if j in s and i not in s and len(s)==k) for k in (1,2,3)])
    # fixed unordered pair; orientation selected from data later, confidence simultaneous both directions
    x=rng.choice([-1,1],(2048,p));x[:,i]=1;x[:,j]=1; y=x.copy();y[:,i]=-1;z=x.copy();z[:,j]=-1;v=y.copy();v[:,j]=-1
    F,G,H,I=map(f,(x,y,z,v)); di=(F-G+H-I)/4;dj=(F+G-H-I)/4
    bi=sum(abs(c) for s,c in co.items() if i in s and j not in s);bj=sum(abs(c) for s,c in co.items() if j in s and i not in s)
    for budget in (512,8192):
     n=budget//4; d,e=di[:n],dj[:n]; aa,bb=a,b; U,V=bi,bj
     if np.mean(d*d)<np.mean(e*e):d,e=e,d;aa,bb=bb,aa;U,V=V,U
     truth=rad(aa,bb); actual=1 if truth>eps else -1
     exact_a=[aa[0],aa[0],aa[1:].sum(),aa[1:].sum()];exact_b=[bb[0],bb[0],bb[1:].sum(),bb[1:].sum()]
     for method,ac,bc in [('oracle_partial',exact_a,exact_b),('plugin',plug(d),plug(e)),('finite_global',energy_ci(d,B,alpha/(4*12)),energy_ci(e,B,alpha/(4*12))),('finite_local_oracle',energy_ci(d,U,alpha/(4*12)),energy_ci(e,V,alpha/(4*12)))]:
      l,u=bounds(ac,bc); pred=verdict(l,u)
      rows.append(dict(p=p,mode=mode,rep=rep,pair=int(ix),budget=budget,method=method,covered=bool(l-1e-10<=truth<=u+1e-10),issued=bool(pred),wrong=bool(pred and pred!=actual),positive=bool(pred==1),negative=bool(pred==-1),width=float(u-l)))
summary=[]
for budget in (512,8192):
 for method in ('oracle_partial','plugin','finite_global','finite_local_oracle'):
  r=[x for x in rows if x['budget']==budget and x['method']==method];summary.append(dict(budget=budget,method=method,n=len(r),issued=sum(x['issued'] for x in r),wrong=sum(x['wrong'] for x in r),covered=sum(x['covered'] for x in r),positive=sum(x['positive'] for x in r),negative=sum(x['negative'] for x in r),width=float(np.mean([x['width'] for x in r]))))
Path(__file__).with_name('rc11_results.json').write_text(json.dumps(dict(summary=summary,rows=rows),indent=2));print(json.dumps(summary,indent=2))

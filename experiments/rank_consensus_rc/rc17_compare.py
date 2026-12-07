import numpy as np,json
from itertools import combinations
from scipy.stats import binom
from scipy.optimize import brentq
from pathlib import Path
from rc5_oracle import oracle_radius
from functools import lru_cache
rng=np.random.default_rng(1717)
w=1/np.arange(1,4)**2

def basis(p,q):return [s for k in range(q+1) for s in combinations(range(p),k)]
def design(x,terms):
 out=np.ones((len(x),len(terms)),dtype=np.float32)
 for k in range(1,4):
  ids=[i for i,s in enumerate(terms) if len(s)==k]
  if ids:
   ss=np.array([terms[i] for i in ids]);out[:,ids]=np.prod(x[:,ss],axis=2)
 return out

def fit(x,y,terms,cap):
 F=design(x,terms);y=y.astype(np.float32);res=y.copy();ids=[]
 for _ in range((cap+3)//4):
  scores=np.abs(F.T@res);scores[ids]=-1
  new=np.argsort(scores)[-min(4,cap-len(ids)):];ids.extend(new.tolist());Z=F[:,ids];c=np.linalg.lstsq(Z,y,rcond=1e-6)[0];res=y-Z@c
  if np.mean(res**2)<1e-12:break
 return {terms[i]:float(v) for i,v in zip(ids,c)}
def evaluate(x,co):
 y=np.zeros(len(x))
 for s,c in co.items():y+=c*np.prod(x[:,s],axis=1)
 return y

def project(co,i,j):return {tuple(t for t in s if t!=i):c for s,c in co.items() if i in s and j not in s}
def derivative(co,i):return {tuple(t for t in s if t!=i):c for s,c in co.items() if i in s}
def energy(co):return np.array([sum(c*c for s,c in co.items() if len(s)==k) for k in range(3)])
@lru_cache(None)
def tune(n,alpha):
 best=None
 for k in range(1,102,2):
  m=n//k
  if not m:continue
  b=brentq(lambda p:binom.sf(k//2,k,p)-alpha,1e-12,.5);r=np.sqrt(80*(1-b)/(m*b))
  if r<1 and (best is None or r<best[0]):best=(r,k,m)
 return best

def upper(e):
 t=tune(len(e),.05/6)
 if t is None:return np.inf
 r,k,m=t;return np.median((e[:k*m]**2).reshape(k,m).mean(1))/(1-r)
rows=[]
for p in [20,30]:
 for mode,probs in [('mixed',[1/3]*3),('high',[.05,.15,.8])]:
  for rep in range(2):
   co={}
   for _ in range(80):
    s=tuple(sorted(rng.choice(p,rng.choice([1,2,3],p=probs),replace=False)));co[s]=co.get(s,0)+rng.normal()
   norm=np.linalg.norm(list(co.values()));co={s:c/norm for s,c in co.items()};targets=sorted(rng.choice(p,3,replace=False));pairs=list(combinations(targets,2));val=rng.choice([-1.,1.],(4096,p)).astype(np.float32)
   # orientation fixed by labels, not oracle; test both methods on same directed claims
   for budget in [1024,4096]:
    x=rng.choice([-1.,1.],(budget,p)).astype(np.float32)
    global_fit=fit(x,evaluate(x,co),basis(p,3),80)
    n=budget//4; shared={}
    for i in targets:
     shared[i]=fit(x[:n],evaluate(x[:n],derivative(co,i)),[s for s in basis(p,2) if i not in s],24)
    for i,j in pairs:
     truth=[project(co,i,j),project(co,j,i)];nloc=budget//12
     local=[fit(x[:nloc],evaluate(x[:nloc],t),[s for s in basis(p,2) if i not in s and j not in s],24) for t in truth]
     models={'global':[project(global_fit,i,j),project(global_fit,j,i)],'shared':[{s:c for s,c in shared[i].items() if j not in s},{s:c for s,c in shared[j].items() if i not in s}],'local':local}
     rho=oracle_radius(*np.sqrt([energy(t) for t in truth]),w)
     for name,model in models.items():
      rr=oracle_radius(*np.sqrt([energy(t) for t in model]),w);errs=[evaluate(val,t)-evaluate(val,g) for t,g in zip(truth,model)];delta=np.sqrt(sum(upper(e) for e in errs));lo=max(0,np.sqrt(rr)-delta)**2;hi=(np.sqrt(rr)+delta)**2;decision=1 if lo>.002 else -1 if hi<.002 else 0
      rows.append(dict(p=p,mode=mode,rep=rep,budget=budget,method=name,rho=rho,estimate=rr,cert=int(decision!=0),wrong=int(decision!=0 and (decision==1)!=(rho>.002)),covered=int(lo<=rho<=hi),residual=float(sum(np.mean(e**2) for e in errs))))
   print(p,mode,rep,flush=True)
summary=[]
for budget in [1024,4096]:
 for name in ['global','local','shared']:
  z=[r for r in rows if r['budget']==budget and r['method']==name];summary.append(dict(budget=budget,method=name,n=len(z),mae=float(np.mean([abs(r['rho']-r['estimate']) for r in z])),cert=sum(r['cert'] for r in z),wrong=sum(r['wrong'] for r in z),covered=sum(r['covered'] for r in z),residual=float(np.mean([r['residual'] for r in z]))))
print(summary);Path(__file__).with_name('rc17_results.json').write_text(json.dumps(dict(summary=summary,rows=rows),indent=2))

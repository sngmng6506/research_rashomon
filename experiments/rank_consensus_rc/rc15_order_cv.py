import numpy as np,json
from itertools import combinations
from pathlib import Path
from rc5_oracle import oracle_radius
rng=np.random.default_rng(1515)
w=1/np.arange(1,4)**2

def fit(F,y):
 y0=y-y.mean(); idx=np.argsort(abs(F.T@y0))[-min(24,F.shape[1],len(y)//4):]; Z=F[:,idx]; z=Z.mean(0); c=np.linalg.solve((Z-z).T@(Z-z)+2*np.eye(len(idx)),(Z-z).T@y0); return idx,c

def estimate(F,d,de,n):
 # d=odd, de=even, consecutive independent bases; each base uses two D evaluations
 m=n//2
 def direct(o,e): return np.array([np.mean(e[::2]*e[1::2]),np.mean(o**2),np.mean((e[::2]-e[1::2])**2/2)])
 def cv(o,e):
  io,co=fit(F[:m,:r],o[:m]); ie,ce=fit(F[:m,r:],e[:m]); go=F[m:n,:r][:,io]@co; ge=F[m:n,r:][:,ie]@ce; ev=e[m:]; ov=o[m:]; mu=e[:m].mean();
  # constant energy control uses (e-mu)(e'-mu) product identity, known mean of g=0
  c1=np.mean(ev[::2]*ev[1::2]); c2=np.mean(ov**2-go**2)+co@co; c3=np.mean(((ev[::2]-ev[1::2])**2-(ge[::2]-ge[1::2])**2)/2)+ce@ce
  return np.array([c1,c2,c3])
 io,co=fit(F[:n,:r],d[:n]); ie,ce=fit(F[:n,r:],de[:n]); plug=np.array([de[:n].mean()**2,co@co,ce@ce]);return {'direct':direct(d[:n],de[:n]),'cv':cv(d[:n],de[:n]),'fit_all':plug}
rows=[]
for p in [20,50]:
 r=p-2; terms=list(combinations(range(r),2))
 for mode,prob in [('mixed',[1/3]*3),('high',[.05,.15,.8])]:
  for rep in range(24):
   co={}
   for _ in range(80):
    s=tuple(sorted(rng.choice(p,rng.choice([1,2,3],p=prob),replace=False)));co[s]=co.get(s,0)+rng.normal()
   norm=np.linalg.norm(list(co.values()));co={s:c/norm for s,c in co.items()}; i,j=rng.choice(p,2,replace=False);rest=[k for k in range(p) if k not in (i,j)]; x=rng.choice([-1.,1.],(512,r)); F=np.column_stack([x,x[:,[a for a,b in terms]]*x[:,[b for a,b in terms]]]); data=[];truth=[]
   for u,v in [(i,j),(j,i)]:
    a=np.zeros(3);o=np.zeros(len(x));e=np.zeros(len(x))
    for s,c in co.items():
     if u in s and v not in s:
      k=len(s);a[k-1]+=c*c;z=c*np.prod(x[:,[rest.index(t) for t in s if t!=u]],axis=1)
      if k==2:o+=z
      else:e+=z
    data.append((o,e));truth.append(a)
   if np.mean(data[0][0][:32]**2+data[0][1][:32]**2)<np.mean(data[1][0][:32]**2+data[1][1][:32]**2):data.reverse();truth.reverse()
   rho=oracle_radius(*np.sqrt(truth),w); delta=w@(truth[0]-truth[1]);
   for n in [128,512]:
    est=[estimate(F,o,e,n) for o,e in data]
    for method in est[0]:
     a,b=np.maximum([est[0][method],est[1][method]],0); rr=oracle_radius(np.sqrt(a),np.sqrt(b),w); dd=w@(a-b); rows.append(dict(p=p,mode=mode,rep=rep,n=n,method=method,energy_mae=float(np.mean(abs(np.array([a,b])-truth))),radius_mae=abs(rr-rho),contrast_mae=abs(dd-delta),correct=bool((rr>.002)==(rho>.002))))
summary=[]
for n in [128,512]:
 for method in ['direct','cv','fit_all']:
  z=[r for r in rows if r['n']==n and r['method']==method];summary.append(dict(n=n,method=method,**{k:float(np.mean([r[k] for r in z])) for k in ['energy_mae','radius_mae','contrast_mae','correct']}))
Path(__file__).with_name('rc15_results.json').write_text(json.dumps(dict(summary=summary,rows=rows),indent=2));print(json.dumps(summary,indent=2))

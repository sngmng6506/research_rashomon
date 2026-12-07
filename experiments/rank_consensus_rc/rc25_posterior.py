import numpy as np,json
from itertools import combinations
from scipy.linalg import cho_factor,cho_solve
from rc5_oracle import oracle_radius
rng=np.random.default_rng(2525)
p=12; q=3; subsets=[s for k in range(1,4) for s in combinations(range(p),k)]; deg=np.array([len(s) for s in subsets]); d=len(deg); w=1/np.arange(1,4)**2
pairs=[(0,1),(0,2),(1,2)]; masks=np.array([[[int(i in s and j not in s and len(s)==k) for s in subsets] for k in range(1,4)] for i,j in pairs+[(j,i) for i,j in pairs]])
M=masks.reshape(18,d).T

def energies(b): return (b*b@M).reshape(-1,6,3)
def radii(e):
 a=e[:,:3]; b=e[:,3:]; a,b=np.concatenate([a,b],axis=1),np.concatenate([b,a],axis=1)
 pos=(a-b)@w>0; lo=np.zeros(pos.shape); hi=np.ones_like(lo)*(1-1e-12)
 for _ in range(42):
  t=(lo+hi)/2; z=t[...,None]*w; g=np.sum(w*(a/(1+z)**2-b/(1-z)**2),axis=-1); lo=np.where(g>0,t,lo); hi=np.where(g>0,hi,t)
 z=((lo+hi)/2)[...,None]*w
 return np.where(pos,np.sum(a*(z/(1+z))**2+b*(z/(1-z))**2,axis=-1),0)
def delta(e): return (e[:,:3]-e[:,3:])@w

def variance(r): return np.array(r)[deg-1]/np.bincount(deg)[deg]
prior=variance([.2,.3,.5]); noise=.05; rows=[]; maxerr=0
for mode,truthvar in [('matched',prior),('shift_high',variance([.02,.08,.9]))]:
 for n in [48,96]:
  for task in range(60):
   X=rng.choice([-1.,1.],size=(n,p)); A=np.stack([X[:,s].prod(axis=1) for s in subsets],axis=1); beta=rng.normal(size=d)*np.sqrt(truthvar); y=A@beta+rng.normal(size=n)*noise
   H=cho_factor((A*prior)@A.T+noise**2*np.eye(n)); G=prior[:,None]*A.T; T=cho_solve(H,G.T).T; mu=T@y; diag=prior-np.sum(T*G,axis=1)
   z=rng.normal(size=(512,d))*np.sqrt(prior); samples=z+(y-z@A.T-rng.normal(size=(512,n))*noise)@T.T
   e=energies(beta[None]); r=radii(e)[0]; dr=delta(e)[0]; em=energies(mu[None]); ec=em+(diag@M).reshape(1,6,3); rs=radii(energies(samples)); ds=delta(energies(samples));
   for k in range(3): maxerr=max(maxerr,abs(r[k]-oracle_radius(np.sqrt(e[0,k]),np.sqrt(e[0,k+3]),w)))
   for name,rhat,dhat in [('plugin',radii(em)[0],delta(em)[0]),('trace_plugin',radii(ec)[0],delta(ec)[0]),('posterior_median',np.median(rs,axis=0),np.median(ds,axis=0)),('posterior_mean',rs.mean(axis=0),ds.mean(axis=0))]:
    rows.append(dict(mode=mode,n=n,task=task,method=name,rmae=float(np.mean(abs(rhat-r))),dmse=float(np.mean((dhat-dr)**2)),rank=float(np.mean((dhat>0)==(dr>0))),coverage=float(np.mean((r>=np.quantile(rs,.025,axis=0))&(r<=np.quantile(rs,.975,axis=0))))))
summary=[]
for mode in ['matched','shift_high']:
 for n in [48,96]:
  for method in ['plugin','trace_plugin','posterior_median','posterior_mean']:
   a=[r for r in rows if (r['mode'],r['n'],r['method'])==(mode,n,method)]; summary.append(dict(mode=mode,n=n,method=method,**{k:float(np.mean([r[k] for r in a])) for k in ['rmae','dmse','rank','coverage']}))
print(json.dumps(summary,indent=2)); print('oracle error',maxerr)
json.dump(dict(summary=summary,rows=rows,max_oracle_error=maxerr),open('/mnt/data/rc25_results.json','w'),indent=2)

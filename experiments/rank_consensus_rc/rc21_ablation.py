import numpy as np,json,time
from itertools import combinations
from pathlib import Path
from rc5_oracle import oracle_radius
from rc18_dense import design,ridge
rng=np.random.default_rng(2121); w=1/np.arange(1,4)**2
rows=[]
for p in (20,30):
 sets=[np.array(list(combinations(range(p),k))) for k in (1,2,3)]; ss=[tuple(s) for a in sets for s in a]; deg=np.array([len(s) for s in ss]); pairs=list(combinations(range(3),2)); masks={i:np.array([i in s for s in ss]) for i in range(3)}
 target=np.logical_or.reduce(list(masks.values()))
 for mode in ('dense','factorized'):
  for rep in range(4):
   u=rng.normal(size=p); beta=rng.normal(size=len(ss)) if mode=='dense' else np.array([np.prod(u[list(s)]) for s in ss])
   for k in (1,2,3): beta[deg==k]*=np.sqrt([.2,.3,.5][k-1])/np.linalg.norm(beta[deg==k])
   for B in (256,1024):
    x=rng.choice([-1,1],size=(B,p)); A=design(x,sets); y=A@beta
    base=rng.choice([-1,1],size=(B//4,p)); blocks=[base]
    for i in range(3):
     z=base.copy();z[:,i]*=-1;blocks.append(z)
    S=design(np.concatenate(blocks),sets); v=S@beta; n=B//4
    est={}
    for name,M,t in [('A',A,y),('C',S,v)]:
     start=time.perf_counter(); c=ridge(M,t);est[name]=({i:c[masks[i]] for i in masks},time.perf_counter()-start)
     start=time.perf_counter(); ct=np.zeros(len(ss));ct[target]=ridge(M[:,target],t);est[name+'target']=({i:ct[masks[i]] for i in masks},time.perf_counter()-start)
    start=time.perf_counter(); local={i:ridge(S[:n,masks[i]],(v[:n]-v[(i+1)*n:(i+2)*n])/2) for i in masks};est['D']=(local,time.perf_counter()-start)
    for name,(coef,elapsed) in est.items():
     for i,j in pairs:
      def energy(c,i,j):
       m=masks[i];return np.array([np.sum(c[(~masks[j][m])&(deg[m]==k)]**2) for k in (1,2,3)])
      a,b=energy(beta[masks[i]],i,j),energy(beta[masks[j]],j,i); ah,bh=energy(coef[i],i,j),energy(coef[j],j,i)
      d=w@(a-b);dh=w@(ah-bh); re=np.mean([abs(oracle_radius(np.sqrt(x),np.sqrt(y),w)-oracle_radius(np.sqrt(xx),np.sqrt(yy),w)) for x,y,xx,yy in [(a,b,ah,bh),(b,a,bh,ah)]])
      rows.append(dict(p=p,mode=mode,rep=rep,budget=B,method=name,pair=[i,j],radius_error=float(re),contrast_error=float(abs(d-dh)),correct=bool(d*dh>0),fit_seconds=elapsed))
Path(__file__).with_name('rc21_results.json').write_text(json.dumps(rows,indent=2))
for B in (256,1024):
 for m in ('A','Atarget','C','Ctarget','D'):
  a=[r for r in rows if r['budget']==B and r['method']==m];print(B,m,len(a),*[round(float(np.mean([r[k] for r in a])),7) for k in ('radius_error','contrast_error','correct','fit_seconds')])

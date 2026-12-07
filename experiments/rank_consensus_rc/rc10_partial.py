import numpy as np,json
from itertools import combinations
from pathlib import Path
from rc5_oracle import oracle_radius
rng=np.random.default_rng(1010)
w=1/np.arange(1,4)**2
rows=[]
for p in (20,50,100):
 for mode,prob in [('mixed',[1/3]*3),('high',[.05,.15,.8])]:
  for rep in range(8):
   A=np.zeros((p,3));B=np.zeros((p,p,3));co={}
   for _ in range(80):
    k=rng.choice([1,2,3],p=prob);s=tuple(sorted(rng.choice(p,k,replace=False)));co[s]=co.get(s,0)+rng.normal()
   norm=sum(c*c for c in co.values())
   for s,c in co.items():
    v=c*c/norm;k=len(s)-1;A[list(s),k]+=v
    for i,j in combinations(s,2):B[i,j,k]+=v;B[j,i,k]+=v
   J=A@w;T=A.sum(1);first=A[:,0]
   counts={m:dict(cert=0,correct=0,width=0.,rev=0,exact=0) for m in ['total','first','joint']};n=0;truth_yes=0
   for i,j in list(combinations(range(p),2))[::max(1,p//10)]:
    # direction selected by observed total, not oracle
    if T[i]<T[j]:i,j=j,i
    if abs(T[i]-T[j])<1e-14:continue
    a=np.maximum(A[i]-B[i,j],0);b=np.maximum(A[j]-B[i,j],0)
    r=oracle_radius(np.sqrt(a),np.sqrt(b),w); n+=1;truth_yes+=r>.002
    # joint total unknown: relax by setting common energy to zero for pessimistic bounds? avoid this; only importance bounds for total/first; radius bounds use joint total.
    for mode2 in ['total','first','joint']:
     if mode2=='total':lo=T[i]/9-T[j];hi=T[i]-T[j]/9;target=J[i]-J[j];threshold=0
     elif mode2=='first':lo=first[i]+(T[i]-first[i])/9-first[j]-(T[j]-first[j])/4;hi=first[i]+(T[i]-first[i])/4-first[j]-(T[j]-first[j])/9;target=J[i]-J[j];threshold=0
     else:
      x=max(0,a.sum()-a[0]);y=max(0,b.sum()-b[0]);lo=oracle_radius(np.sqrt([a[0],0,x]),np.sqrt([b[0],y,0]),w);hi=oracle_radius(np.sqrt([a[0],x,0]),np.sqrt([b[0],0,y]),w);target=r;threshold=.002
     assert lo<=target+1e-10 and target<=hi+1e-10,(lo,target,hi)
     d=counts[mode2];d['width']+=hi-lo;d['cert']+=lo>threshold+1e-12;d['rev']+=hi<threshold-1e-12;d['correct']+=int(lo>threshold+1e-12 and target>threshold);d['exact']+=target>threshold
   rows.append(dict(p=p,mode=mode,rep=rep,n=n,counts=counts))
summary=[]
for p in (20,50,100):
 for mode in ('mixed','high'):
  rr=[r for r in rows if r['p']==p and r['mode']==mode];n=sum(r['n'] for r in rr)
  for m in ['total','first','joint']:
   d={k:sum(r['counts'][m][k] for r in rr) for k in rr[0]['counts'][m]};summary.append(dict(p=p,mode=mode,method=m,n=n,positive=d['cert']/n,negative=d['rev']/n,truth_positive=d['exact']/n,width=d['width']/n,false_positive=d['cert']-d['correct']))
Path(__file__).with_name('rc10_results.json').write_text(json.dumps(dict(summary=summary,rows=rows),indent=2,default=lambda x:x.item()));print(json.dumps(summary,default=lambda x:x.item()))

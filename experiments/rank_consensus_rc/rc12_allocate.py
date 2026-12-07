import numpy as np,json
from pathlib import Path
from itertools import combinations
from rc5_oracle import oracle_radius
# Fixed protocol: 12 pairs, 5 looks, 95% simultaneous per function.
rng=np.random.default_rng(1212); looks=np.array([128,256,512,1024,2048]); K=12; eps=.002; delta=.05/(K*2*2*len(looks)); w=1/np.arange(1,4)**2

def rad(a,b):return oracle_radius(np.sqrt(np.maximum(a,0)),np.sqrt(np.maximum(b,0)),w)
def interval(x,lo,hi):
 n=len(x); l=np.log(4/delta); r=np.sqrt(2*x.var(ddof=1)*l/n)+7*(hi-lo)*l/(3*(n-1));return max(lo,x.mean()-r),min(hi,x.mean()+r)
def ci(x,B):
 l,u=interval(x,-B,B); a=0 if l<=0<=u else min(l*l,u*u); b=max(l*l,u*u); t,v=interval(x*x,0,B*B);return a,b,max(0,t-b),max(0,v-a)
def bounds(a,b):return rad([a[0],0,a[2]],[b[1],b[3],0]),rad([a[1],a[3],0],[b[0],0,b[2]])
def run(tab,truth,policy,budget):
 idx=np.zeros(K,dtype=int); cost=K*looks[0]; lo=tab[:,0,0].copy(); hi=tab[:,0,1].copy()
 while True:
  ok=(lo>eps)|(hi<eps); cand=[i for i in range(K) if not ok[i] and idx[i]<len(looks)-1 and cost+looks[idx[i]+1]-looks[idx[i]]<=budget]
  if not cand:break
  if policy=='uniform': i=min(cand,key=lambda j:idx[j])
  elif policy=='random': i=rng.choice(cand)
  else:
   # heuristic: normalized distance from threshold, discounted by incremental cost
   i=max(cand,key=lambda j:abs((lo[j]+hi[j])/2-eps)/max(hi[j]-lo[j],1e-15)/np.sqrt(looks[idx[j]+1]-looks[idx[j]]))
  cost+=looks[idx[i]+1]-looks[idx[i]];idx[i]+=1;lo[i]=max(lo[i],tab[i,idx[i],0]);hi[i]=min(hi[i],tab[i,idx[i],1])
 pred=np.where(lo>eps,1,np.where(hi<eps,-1,0));return dict(issued=int(np.count_nonzero(pred)),wrong=int(np.sum((pred!=0)&(pred!=truth))),cost=int(cost*4),covered=bool(np.all(lo<=hi)))
rows=[]
for p in (20,50):
 for mode,prob in [('mixed',[1/3]*3),('high',[.05,.15,.8])]:
  for rep in range(10):
   co={}
   for _ in range(80):
    s=tuple(sorted(rng.choice(p,rng.choice([1,2,3],p=prob),replace=False)));co[s]=co.get(s,0)+rng.normal()
   norm=np.linalg.norm(list(co.values()));co={s:c/norm for s,c in co.items()};B=sum(abs(c) for c in co.values()); pairs=list(combinations(range(p),2)); tabs={m:[] for m in ('global','local_oracle')};truth=[]
   for ix in rng.choice(len(pairs),K,replace=False):
    i,j=pairs[ix]; x=rng.choice([-1,1],(looks[-1],p)); ds=[]; energies=[]; bs=[]
    for u,v in ((i,j),(j,i)):
     terms=[(s,c) for s,c in co.items() if u in s and v not in s];d=np.zeros(len(x));a=np.zeros(3)
     for s,c in terms:
      rem=tuple(k for k in s if k!=u);d+=c*np.prod(x[:,rem],axis=1);a[len(s)-1]+=c*c
     ds.append(d);energies.append(a);bs.append(sum(abs(c) for s,c in terms))
    # orientation frozen at pilot; confidence covers both sides
    if np.mean(ds[0][:128]**2)<np.mean(ds[1][:128]**2):ds.reverse();energies.reverse();bs.reverse()
    truth.append(1 if rad(*energies)>eps else -1)
    for m in tabs:
     bb=bs if m=='local_oracle' else [B,B];tabs[m].append([bounds(ci(ds[0][:n],bb[0]),ci(ds[1][:n],bb[1])) for n in looks])
   for m,tab in tabs.items():
    for budget in (K*512,K*1024):
     for pol in ('uniform','random','priority'):
      rows.append(dict(p=p,mode=mode,rep=rep,bound=m,budget=budget*4,policy=pol,**run(np.array(tab),np.array(truth),pol,budget)))
summary=[]
for m in ('global','local_oracle'):
 for budget in (K*512*4,K*1024*4):
  for pol in ('uniform','random','priority'):
   r=[x for x in rows if (x['bound'],x['budget'],x['policy'])==(m,budget,pol)];summary.append(dict(bound=m,budget=budget,policy=pol,issued=sum(x['issued'] for x in r),wrong=sum(x['wrong'] for x in r),mean_cost=np.mean([x['cost'] for x in r]),total=K*len(r)))
Path(__file__).with_name('rc12_results.json').write_text(json.dumps(dict(summary=summary,rows=rows),indent=2));print(summary)

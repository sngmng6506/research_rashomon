import numpy as np,json
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from scipy.stats import rankdata
from pathlib import Path
# Independent functions; equal query budget for all estimators. Fixed settings, exploratory.
def sample(rng,p,budget,ood=False):
 co={}
 for _ in range(80):
  k=rng.choice([1,2,3],p=[.05,.15,.8] if ood else [1/3]*3)
  s=tuple(sorted(rng.choice(p,k,replace=False)));co[s]=co.get(s,0)+rng.normal()
 sets=list(co);b=np.array(list(co.values()));b/=np.linalg.norm(b)
 J=np.zeros(p)
 for s,c in zip(sets,b):J[list(s)]+=c*c/len(s)**2
 n=budget//2;t=np.array([.05,.35,.8]);w=np.linalg.solve(np.array([t**k for k in range(3)]),[1,1/4,1/9]);tt=t[rng.choice(3,n,p=w),None]
 x=rng.choice([-1,1],(n,p));m=rng.random((n,p))<tt;y=np.where(m,x,rng.choice([-1,1],(n,p)))
 def f(x):
  v=np.zeros(len(x))
  for s,c in zip(sets,b):v+=c*np.prod(x[:,s],axis=1)
  return v
 a,c=f(x),f(y);score=(m-tt)/(tt*(1-tt));v=a[:,None]*c[:,None]*score; raw=v.mean(0);se=v.std(0,ddof=1)/np.sqrt(n)
 # two independent halves for an unbiased estimate of first-order energy
 h=n//2; u=(x[:h]*a[:h,None]).mean(0);z=(x[h:]*a[h:,None]).mean(0);first=u*z
 # use all paired queries for a marginal-correlation score; pairs are dependent
 corr=((x*a[:,None]).mean(0)+(y*c[:,None]).mean(0))/2
 # one-variable flip-free conditional score: paired covariance stratified by t
 strata=np.stack([v[(tt[:,0]==t0)].mean(0) if np.any(tt[:,0]==t0) else np.zeros(p) for t0 in t],1)
 F=np.column_stack([raw,se,first,corr**2,abs(corr),strata, np.full(p,1/p),np.full(p,np.log(budget))])
 return F,J

def project(v,cap=1.):
 a=np.maximum(v,0)
 if a.sum()<=cap:return a
 u=np.sort(v)[::-1];cs=np.cumsum(u)-cap;k=np.flatnonzero(u>cs/np.arange(1,len(u)+1))[-1];return np.maximum(v-cs[k]/(k+1),0)
def metrics(a,j):
 i,k=np.triu_indices(len(j),1);d=j[i]-j[k];ok=abs(d)>1e-12;s=np.sign(a[i]-a[k]);return [float(np.mean(abs(a-j))),float(np.mean((s[ok]==np.sign(d[ok]))+.5*(s[ok]==0))) if ok.any() else float('nan')]
def main():
 rng=np.random.default_rng(812);rows=[]
 for p in [20,50,100]:
  for budget in [512,2048]:
   train=[sample(rng,p,budget) for _ in range(100)];X=np.concatenate([a for a,j in train]);Y=np.concatenate([j for a,j in train]);
   ridge=Ridge(alpha=1e-2).fit(X,Y);gb=HistGradientBoostingRegressor(max_iter=80,max_leaf_nodes=15,l2_regularization=1).fit(X,Y)
   for regime in ['IID','OOD']:
    for rep in range(40):
     F,j=sample(rng,p,budget,regime=='OOD');raw=F[:,0];first=F[:,2];corr=F[:,3];se=F[:,1];
     # classical positive-part empirical Bayes normal-means shrinkage
     tau=max(0,float(np.var(raw)-np.mean(se**2)));eb=raw.mean()+tau/(tau+se**2+1e-15)*(raw-raw.mean())
     methods={'direct':raw,'simplex':project(raw),'EB':project(eb),'first_order':project(first),'corr_squared':project(corr),'ridge':project(ridge.predict(F)),'boosted':project(gb.predict(F))}
     for name,a in methods.items():
      mae,acc=metrics(a,j);rows.append(dict(p=p,budget=budget,regime=regime,rep=rep,method=name,mae=mae,acc=acc))
 summary=[]
 for p in [20,50,100]:
  for budget in [512,2048]:
   for regime in ['IID','OOD']:
    for name in methods:
     r=[x for x in rows if (x['p'],x['budget'],x['regime'],x['method'])==(p,budget,regime,name)];summary.append(dict(p=p,budget=budget,regime=regime,method=name,mae=float(np.mean([x['mae'] for x in r])),acc=float(np.mean([x['acc'] for x in r]))))
 Path(__file__).with_name('rc8_results.json').write_text(json.dumps(dict(seed=812,summary=summary,raw=rows),indent=2));
 for b in [512,2048]:
  for reg in ['IID','OOD']:
   print(b,reg,[(name,round(np.mean([x['acc'] for x in summary if x['budget']==b and x['regime']==reg and x['method']==name])*100,2),round(np.mean([x['mae'] for x in summary if x['budget']==b and x['regime']==reg and x['method']==name]),5)) for name in methods])
if __name__=='__main__':main()

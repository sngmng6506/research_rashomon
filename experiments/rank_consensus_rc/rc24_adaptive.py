import os
os.environ['OPENBLAS_NUM_THREADS']='1'; os.environ['OMP_NUM_THREADS']='1'
import numpy as np,json
from itertools import combinations,product
from scipy.linalg import cho_factor,cho_solve
from sklearn.linear_model import Ridge
from pathlib import Path
from rc5_oracle import oracle_radius
rng=np.random.default_rng(2424); p=12;n=96
S=[s for k in (1,2,3) for s in combinations(range(p),k)]; k=np.array([len(s) for s in S]); d=np.bincount(k)[1:]; pairs=list(combinations(range(4),2)); E=np.array([[(k==l)&np.array([i in s and j not in s for s in S]) for l in (1,2,3)] for i,j in pairs+[(j,i) for i,j in pairs]]); W=1/np.arange(1,4)**2
weights=np.array([[1,a,b] for a,b in product([.03,.1,.3,1,3],repeat=2)]+[(d[0]/d).tolist()]); uniform=np.where((weights==1).all(1))[0][0]
def rad(b):
 a=np.sqrt(np.maximum(E@(b*b),0));return np.array([oracle_radius(a[i],a[(i+6)%12],W) for i in range(12)])
def task(mass):
 b=rng.normal(size=len(S))*np.sqrt(mass[k-1]/d[k-1]);X=rng.choice([-1.,1.],(n,p)); A=np.column_stack([X[:,s].prod(1) for s in S]);y=A@b;r=rad(b); Ks=np.array([A[:,k==l]@A[:,k==l].T for l in (1,2,3)]); losses=[]; ranks=[]; ll=[]
 for w in weights:
  K=np.einsum('i,ijk->jk',w,Ks); c=cho_factor(K+1e-6*np.eye(n));alpha=cho_solve(c,y); h=w[k-1]*(A.T@alpha); rr=rad(h);losses.append(np.mean(abs(rr-r)));ranks.append(np.mean((rr[:6]>rr[6:])==(r[:6]>r[6:])));ll.append(np.log(np.diag(c[0])).sum()+n/2*np.log(max(y@alpha/n,1e-15)))
 ll=np.array(ll); feat=(ll-ll.min())/n
 return feat,np.array(losses),np.array(ranks)
def batch(masses):
 a=[task(m) for m in masses];return tuple(np.stack(x) for x in zip(*a))
F,L,R=batch(rng.dirichlet([2,2,2],size=120)); fixed=L.mean(0).argmin(); model=Ridge(alpha=10).fit(F,L/np.maximum(L.mean(1,keepdims=True),1e-12))
out={'seed':2424,'train_tasks':120,'test_tasks_per_group':60,'fixed_weight':weights[fixed].tolist(),'results':{}}
for name,masses in [('IID',rng.dirichlet([2,2,2],size=60)),('OOD_high',np.tile([.02,.08,.9],(60,1))),('OOD_low',np.tile([.9,.08,.02],(60,1)))]:
 f,l,r=batch(masses); idx=np.arange(len(l)); choices={'uniform':np.full(len(l),uniform),'fixed_meta':np.full(len(l),fixed),'empirical_bayes':f.argmin(1),'adaptive_ridge':model.predict(f).argmin(1)};res={}
 for label,c in choices.items():res[label]={'mae':float(l[idx,c].mean()),'rank_accuracy':float(r[idx,c].mean()),'selected_counts':np.bincount(c,minlength=len(weights)).tolist()}
 diff=l[idx,choices['empirical_bayes']]-l[idx,choices['adaptive_ridge']];boot=np.random.default_rng(99).choice(diff,(10000,len(diff))).mean(1);res['adaptive_gain_vs_EB']=[float(diff.mean()),*np.quantile(boot,[.025,.975]).tolist()];res['raw_losses']={label:l[idx,c].tolist() for label,c in choices.items()};out['results'][name]=res
Path(__file__).with_name('rc24_results.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:{a:b for a,b in v.items() if a!='raw_losses'} for k,v in out['results'].items()},indent=1));print('fixed',out['fixed_weight'])

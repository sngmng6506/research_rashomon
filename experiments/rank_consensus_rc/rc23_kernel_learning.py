import os
os.environ['OPENBLAS_NUM_THREADS']='1'; os.environ['OMP_NUM_THREADS']='1'
import numpy as np,json
from itertools import combinations,product
from pathlib import Path
from scipy.linalg import solve
from rc5_oracle import oracle_radius
P=12; N=96; W=1/np.arange(1,4)**2; rng=np.random.default_rng(2323)
sets=[list(combinations(range(P),k)) for k in (1,2,3)]; S=sum(sets,[]); k=np.array([len(s) for s in S]); d=np.array([len(s) for s in sets]); pairs=list(combinations(range(4),2)); masks=np.array([[i in s and j not in s for s in S] for i,j in pairs]+[[j in s and i not in s for s in S] for i,j in pairs]); E=np.stack([masks*(k==l) for l in (1,2,3)],axis=1)
def radius(b):
 a=np.sqrt(np.maximum(0,E@ (b*b))); return np.array([oracle_radius(a[i],a[i+6],W) for i in range(6)]+[oracle_radius(a[i+6],a[i],W) for i in range(6)])
# weights are relative coefficient prior variances; fix first weight, tune two ratios
weights=np.array(list(product([.03,.1,.3,1,3],repeat=2))); weights=np.column_stack([np.ones(len(weights)),weights]); weights=np.vstack([weights, (1/d)/(1/d[0])]); labels=[str(tuple(w)) for w in weights]; base=np.where(np.all(weights==1,axis=1))[0][0]; equal=len(weights)-1

def task(mass):
 b=rng.normal(size=len(S))*np.sqrt(mass[k-1]/d[k-1]); X=rng.choice([-1.,1.],(N,P)); A=np.column_stack([X[:,s].prod(1) for s in S]); y=A@b; r=radius(b); pred=[]; rad=[]; rank=[]
 for w in weights:
  v=w[k-1]; h=v*(A.T@solve((A*v)@A.T+1e-6*np.eye(N),y,assume_a='pos')); rr=radius(h); pred.append(np.sum((h-b)**2)); rad.append(np.mean(abs(rr-r))); rank.append(np.mean((rr[:6]>rr[6:])==(r[:6]>r[6:])))
 return np.array([pred,rad,rank])
train=np.array([task(np.array([.2,.3,.5])) for _ in range(32)]); ip=int(train[:,0].mean(0).argmin()); ir=int(train[:,1].mean(0).argmin()); out={'p':P,'budget':N,'train_tasks':32,'selected':{'prediction':weights[ip].tolist(),'radius':weights[ir].tolist()},'results':{}}
for name,mass in [('IID',[.2,.3,.5]),('OOD',[.02,.08,.9])]:
 z=np.array([task(np.array(mass)) for _ in range(40)]); out['results'][name]={label:{'prediction_mse':float(z[:,0,i].mean()),'radius_mae':float(z[:,1,i].mean()),'rank_accuracy':float(z[:,2,i].mean())} for label,i in [('uniform_coefficient',base),('equal_order',equal),('meta_prediction',ip),('meta_radius',ir)]}; diff=z[:,1,ip]-z[:,1,ir]; boot=np.random.default_rng(42).choice(diff,(10000,len(diff)),replace=True).mean(1); out['results'][name]['paired_radius_gain']=[float(diff.mean()),*np.quantile(boot,[.025,.975]).tolist()]
Path(__file__).with_name('rc23_results.json').write_text(json.dumps(out,indent=2)); print(json.dumps(out,indent=2))

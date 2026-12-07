import os
os.environ['OPENBLAS_NUM_THREADS']='1'; os.environ['OMP_NUM_THREADS']='1'
import numpy as np, json,time
from itertools import combinations
from scipy.linalg import cho_factor,cho_solve
from scipy.special import ndtr
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import brier_score_loss
from pathlib import Path
# Reuse definitions only, not RC25 experiment loop.
src=Path(__file__).with_name('rc25_posterior.py').read_text(); exec(src.split('prior=variance')[0])
rng=np.random.default_rng(2626); prior=variance([.2,.3,.5]); noise=.05
eps=np.array([0.,.0001,.0005,.001,.002,.005,.01]); W=np.concatenate([masks[:3]@np.ones(d) if False else np.zeros((3,1)),np.zeros((3,1))]) if False else None
# signed weights, six directed pairs
C=(masks[:3]-masks[3:]); C=np.einsum('pkd,k->pd',C,w); C=np.concatenate([C,-C]);
def task(mode,n,m):
 tv=prior if mode=='matched' else variance([.02,.08,.9] if mode=='high' else [.9,.08,.02]); X=rng.choice([-1.,1.],(n,p)); A=np.stack([X[:,s].prod(axis=1) for s in subsets],axis=1); beta=rng.normal(size=d)*np.sqrt(tv); y=A@beta+rng.normal(size=n)*noise
 H=cho_factor((A*prior)@A.T+noise**2*np.eye(n)); G=prior[:,None]*A.T; T=cho_solve(H,G.T).T; mu=T@y; S=np.diag(prior)-T@G.T; diag=np.diag(S); em=energies(mu[None]); ec=em+(diag@M).reshape(1,6,3); rp=radii(em)[0]; rt=radii(ec)[0]; dm=C@(mu**2+diag); dv=2*(C@(S*S)*C).sum(1)+4*((C*mu)@S*(C*mu)).sum(1); sd=np.sqrt(np.maximum(dv,1e-20)); ae=np.concatenate([ec[0,:3],ec[0,3:]]); be=np.concatenate([ec[0,3:],ec[0,:3]]); norm=np.sqrt((ae+be)@(w*w));
 # Gaussian moment approximation to linearized margin at ball radius sqrt(eps)
 normal=ndtr((dm[:,None]-2*norm[:,None]*np.sqrt(eps))/sd[:,None]);
 features=np.concatenate([np.repeat(np.column_stack([rp,rt,dm,sd,norm,ae,be,np.full(6,n)]),len(eps),axis=0),np.tile(eps,6)[:,None],normal.reshape(-1,1)],axis=1)
 st=time.perf_counter(); z=rng.normal(size=(m,d))*np.sqrt(prior); samples=z+(y-z@A.T-rng.normal(size=(m,n))*noise)@T.T; rr=radii(energies(samples)); elapsed=time.perf_counter()-st
 probs=(rr[:,:,None]>eps).mean(0); small=(rr[:32,:,None]>eps).mean(0); truth=(radii(energies(beta[None]))[0,:,None]>eps).astype(float)
 return features,probs,small,truth,normal,(rt[:,None]>eps).astype(float),elapsed
train=[task('matched',48 if i%2==0 else 96,128) for i in range(240)]
X=np.concatenate([a[0] for a in train]); Y=np.concatenate([a[1].ravel() for a in train]); model=HistGradientBoostingRegressor(max_iter=160,max_leaf_nodes=15,l2_regularization=2,min_samples_leaf=35,random_state=2626,monotonic_cst=[0]*(X.shape[1]-2)+[-1,0]); st=time.perf_counter(); model.fit(X,Y); fit=time.perf_counter()-st
rows=[]
for mode in ['matched','high','low']:
 for i in range(100):
  f,mc,small,y,normal,trace,elapsed=task(mode,48 if i%2==0 else 96,512); st=time.perf_counter(); pred=np.clip(model.predict(f),0,1).reshape(6,-1); pred=np.minimum.accumulate(pred,axis=1); pt=time.perf_counter()-st
  for name,v in [('MC512',mc),('MC32',small),('Gaussian',normal),('Trace hard',trace),('Learned',pred)]:
   rows.append(dict(mode=mode,task=i,method=name,brier=float(np.mean((v-y)**2)),teacher_mse=float(np.mean((v-mc)**2)),mean_p=float(v.mean()),event=float(y.mean()),seconds=elapsed if name=='MC512' else pt if name=='Learned' else None))
summary=[]
for mode in ['matched','high','low']:
 for name in ['MC512','MC32','Gaussian','Trace hard','Learned']:
  a=[r for r in rows if r['mode']==mode and r['method']==name]; summary.append(dict(mode=mode,method=name,**{k:float(np.mean([r[k] for r in a])) for k in ['brier','teacher_mse','mean_p','event']},seconds=float(np.mean([r['seconds'] for r in a])) if a[0]['seconds'] is not None else None))
print(json.dumps(summary,indent=2)); print('fit seconds',fit); json.dump(dict(summary=summary,rows=rows,fit_seconds=fit,eps=eps.tolist()),open('/mnt/data/rc26_results.json','w'),indent=2)

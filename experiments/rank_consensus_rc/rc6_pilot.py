import numpy as np
from sklearn.neural_network import MLPRegressor
from sklearn.linear_model import Ridge
from scipy.optimize import nnls
from rc5_oracle import generate,oracle_radius
from itertools import combinations
import json,time

def run():
 rng=np.random.default_rng(607); p=8;q=3; pairs=list(combinations(range(p),2)); w=1/np.arange(1,q+1)**2
 # Shared passive random-mask queries: each pair of evaluations costs two calls.
 def task(mode,n):
  J,A,B,v,M,k=generate(p,q,rng,mode); beta=np.sqrt(v)*rng.choice([-1,1],len(v)); mask=rng.random((n,p))<rng.choice([.25,.5,.75],n)[:,None]; x=rng.choice([-1,1],(n,p)); y=np.where(mask,x,rng.choice([-1,1],(n,p)))
  def f(x): return np.prod(np.where(M.T[None,:,:],x[:,None,:],1),axis=2)@beta
  prod=f(x)*f(y); features=[]; targets=[]; classical=[]
  for i,j in pairs:
   # conditional mask group moments by number of remaining retained variables, using random iid masks at varying t; exact design uses known mask.
   # use actual random mask and symmetric polynomial averages of other coordinates.
   rest=mask[:,[l for l in range(p) if l not in (i,j)]].sum(1); m=p-2
   from scipy.special import comb
   H=np.stack([comb(rest,d)/comb(m,d) for d in range(q+1)],1)
   U=mask[:,i,None]; V=mask[:,j,None]
   design=np.concatenate([H[:,1:q+1], U*H[:,:q], V*H[:,:q], U*V*H[:,:q-1]],1)
   # nuisance categories: neither, i only, j only, both
   c=nnls(design,prod,maxiter=1000)[0]; a=c[q:2*q]; b=c[2*q:3*q]; both=c[3*q:]; common=np.r_[0,both];
   target=np.r_[A[i]-B[i,j],A[j]-B[i,j],B[i,j]]
   features.append(np.r_[c,design.T@prod/n,prod.mean(),prod.std()]); targets.append(target); classical.append(np.r_[a,b,common])
  return np.array(features),np.array(targets),np.array(classical)
 def metrics(y,pred):
  y=np.maximum(y,0); pred=np.maximum(pred,0); true=(y[:,:q]-y[:,q:2*q])@w; est=(pred[:,:q]-pred[:,q:2*q])@w
  # directional consensus at fixed budget; ties are not strict consensus
  def labels(z):
   out=[]
   for row in z:
    a,b=np.sqrt(row[:q]),np.sqrt(row[q:2*q]); r1=oracle_radius(a,b,w); r2=oracle_radius(b,a,w); out.append(1 if r1>.02 else (-1 if r2>.02 else 0))
   return np.array(out)
  t=labels(y); e=labels(pred); issued=e!=0
  return dict(rank_accuracy=float(np.mean(np.sign(true)==np.sign(est))),contrast_mae=float(np.mean(abs(true-est))),consensus_accuracy=float(np.mean(t==e)),false_consensus_among_issued=float(np.mean(t[issued]!=e[issued])) if issued.any() else None,coverage=float(issued.mean()))
 modes=['additive','sparse','dense','mixed']; results={}
 for n in [64,256]:
  train=[task(modes[i%4],n) for i in range(160)]; test=[task(modes[i%4],n) for i in range(80)]; ood=[task('high',n) for i in range(40)]
  X,Y,C=map(np.concatenate,zip(*train)); model=MLPRegressor(hidden_layer_sizes=(48,32),max_iter=300,random_state=12,early_stopping=False).fit(X,Y); ridge=Ridge(alpha=1).fit(X,Y)
  for name,data in [('iid',test),('high_order_shift',ood)]:
   x,y,c=map(np.concatenate,zip(*data)); results[f'{2*n}_{name}']={'nnls':metrics(y,c),'ridge':metrics(y,ridge.predict(x)),'mlp':metrics(y,model.predict(x))}
  print(n,results,flush=True)
 return results
if __name__=='__main__':
 r=run();open('/mnt/data/rc6_results.json','w').write(json.dumps(r,indent=2))

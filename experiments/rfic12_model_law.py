import numpy as np,json
from sklearn.datasets import load_diabetes,load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge,LogisticRegression
from sklearn.ensemble import RandomForestRegressor,ExtraTreesRegressor,RandomForestClassifier,ExtraTreesClassifier
from sklearn.inspection import permutation_importance
from scipy.special import expit

def run(name,seed):
 X,y=(load_diabetes(return_X_y=True) if name=='diabetes' else load_breast_cancer(return_X_y=True)); cl=name!='diabetes'; rng=np.random.default_rng(seed)
 if not cl:y=(y-y.mean())/y.std()
 tr,rest=train_test_split(np.arange(len(y)),test_size=.5,random_state=seed,stratify=y if cl else None)
 va,te=train_test_split(rest,test_size=.5,random_state=seed+1,stratify=y[rest] if cl else None)
 models=[]
 for a in [.01,.1,1,10,100]:models.append(('linear',make_pipeline(StandardScaler(),LogisticRegression(C=1/a,max_iter=2000) if cl else Ridge(alpha=a))))
 for cls in ([RandomForestClassifier,ExtraTreesClassifier] if cl else [RandomForestRegressor,ExtraTreesRegressor]):
  for depth in [3,6,None]:
   for s in range(3):models.append((cls.__name__,cls(n_estimators=40,max_depth=depth,random_state=s,n_jobs=1)))
 losses=[]; preds=[]
 for family,m in models:
  m.fit(X[tr],y[tr]);p=m.predict_proba(X[va])[:,1] if cl else m.predict(X[va]);losses.append(np.mean((p-y[va])**2))
 losses=np.array(losses); eligible=np.flatnonzero(losses<=losses.min()*1.10); anchor=losses.argmin()
 for i in eligible:
  m=models[i][1]; pred=lambda x:m.predict_proba(x)[:,1] if cl else m.predict(x); base=pred(X[te]); scores=[]
  for j in range(X.shape[1]):
   vals=[]
   for s in range(4):
    x=X[te].copy();x[:,j]=x[np.random.default_rng(seed*1000+j*4+s).permutation(len(x)),j];vals.append(np.mean((base-pred(x))**2))
   scores.append(np.mean(vals))
  preds.append(scores)
 I=np.array(preds);i,j=np.triu_indices(X.shape[1],1);Z=(I[:,i]>I[:,j]).astype(float); labels=np.array([models[i][0] for i in eligible]); families=np.unique(labels); Q=np.array([Z[labels==f].mean(0) for f in families]);q=Z.mean(0);balanced=Q.mean(0);lo=Q.min(0);hi=Q.max(0)
 shifts=[];flips=[];balerr=[]
 for f in families:
  w=np.where(labels==f,10.,1.);qp=np.average(Z,axis=0,weights=w); shifts.append(np.abs(qp-q));flips.append(np.count_nonzero((q-.5)*(qp-.5)<0));Qp=np.array([np.average(Z[labels==g],axis=0,weights=w[labels==g]) for g in families]);balerr.append(np.max(np.abs(Qp.mean(0)-balanced)))
 def bound(v,rho):
  w=np.ones(len(v))/len(v);ix=np.argsort(v);left=0;right=len(v)-1
  while rho>1e-12 and left<right:
   a,b=ix[left],ix[right];t=min(rho,w[a],1-w[b]);w[a]-=t;w[b]+=t;rho-=t
   if w[a]<1e-12:left+=1
   if w[b]>1-1e-12:right-=1
  return w@v
 l25=np.array([-bound(-v,.25) for v in Q.T]);h25=np.array([bound(v,.25) for v in Q.T]);assert np.all(l25<=balanced+1e-12) and np.all(h25>=balanced-1e-12)
 return dict(dataset=name,seed=seed,eligible=len(eligible),family_counts={str(f):int((labels==f).sum()) for f in families},pairs=len(q),ties=int((I[:,i]==I[:,j]).sum()),nonunanimous=int(((q>0)&(q<1)).sum()),max_duplication_probability_shift=float(np.max(shifts)),max_strict_flips=int(max(flips)),balanced_invariance_error=float(max(balerr)),instance_vs_balanced_strict_flips=int(np.sum((q-.5)*(balanced-.5)<0)),family_interval_mean_width=float(np.mean(hi-lo)),family_interval_ambiguous=int(np.sum((lo<=.5)&(hi>=.5))),tv025_ambiguous=int(np.sum((l25<=.5+1e-12)&(h25>=.5-1e-12))))
if __name__=='__main__':
 print(json.dumps([run(name,s) for name in ['diabetes','breast_cancer'] for s in [11,22,33]],indent=2))

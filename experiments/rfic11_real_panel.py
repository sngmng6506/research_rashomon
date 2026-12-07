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
 I=np.array(preds); a=I[np.flatnonzero(eligible==anchor)[0]];i,j=np.triu_indices(X.shape[1],1); Z=I[:,i]>I[:,j]; ties=I[:,i]==I[:,j]; q=Z.mean(0); choice=a[i]>a[j]; majority=q>.5
 anchor_loss=np.mean(np.where(choice,1-q,q)); oracle_loss=np.mean(np.minimum(q,1-q))
 mask=eligible!=anchor
 out={'dataset':name,'seed':seed,'candidate_count':len(models),'eligible':len(eligible),'families':[models[i][0] for i in eligible],'best_loss':float(losses.min()),'pairs':len(q),'nonunanimous_pairs':int(((q>0)&(q<1)).sum()),'anchor_vs_majority':int((choice!=majority).sum()),'anchor_expected_error':float(anchor_loss),'majority_expected_error':float(oracle_loss),'tie_fraction':float(ties.mean())}
 if mask.any():
  q2=Z[mask].mean(0);out['anchor_excluded_expected_error']=float(np.mean(np.where(choice,1-q2,q2)))
 if len(eligible)>=4:
  from itertools import combinations
  losses2=[]
  aidx=int(np.flatnonzero(eligible==anchor)[0])
  for held in range(len(eligible)):
   if held==aidx: continue
   available=[m for m in range(len(eligible)) if m not in (held,aidx)]
   for subset in combinations(available,2):
    votes=Z[list(subset)].sum(0)
    ytrue=Z[held]
    probs=[choice.astype(float), (votes+.5)/3, (votes+choice+.5)/4]
    losses2.append([np.mean((p-ytrue)**2) for p in probs])
  out['loo_brier_anchor_two_votes_anchor_plus_two']=np.mean(losses2,axis=0).tolist()
  out['loo_combinations']=len(losses2)
 return out
if __name__=='__main__':
 results=[run(name,s) for name in ['diabetes','breast_cancer'] for s in [11,22,33]];print(json.dumps(results,indent=2))

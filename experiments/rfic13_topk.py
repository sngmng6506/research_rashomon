import numpy as np,json,itertools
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
 tr,rest=train_test_split(np.arange(len(y)),test_size=.5,random_state=seed,stratify=y if cl else None)
 va,rest=train_test_split(rest,test_size=.5,random_state=seed+1,stratify=y[rest] if cl else None)
 ex,te=train_test_split(rest,test_size=.5,random_state=seed+2)
 if not cl:y=(y-y[tr].mean())/y[tr].std()
 models=[]
 for a in [.01,.1,1,10,100]:models.append(('linear',make_pipeline(StandardScaler(),LogisticRegression(C=1/a,max_iter=2000) if cl else Ridge(alpha=a))))
 for cls in ([RandomForestClassifier,ExtraTreesClassifier] if cl else [RandomForestRegressor,ExtraTreesRegressor]):
  for depth in [3,6,None]:
   for s in range(3):models.append((cls.__name__,cls(n_estimators=40,max_depth=depth,random_state=s,n_jobs=1)))
 losses=[]
 for _,m in models:
  m.fit(X[tr],y[tr]);p=m.predict_proba(X[va])[:,1] if cl else m.predict(X[va]);losses.append(np.mean((p-y[va])**2))
 losses=np.array(losses); ids=np.flatnonzero(losses<=losses.min()*1.1); anchor=np.argmin(losses); labels=np.array([models[i][0] for i in ids]); families=np.unique(labels)
 def imp(rows,offset):
  out=[]
  for i in ids:
   m=models[i][1]; pred=lambda x:m.predict_proba(x)[:,1] if cl else m.predict(x);base=pred(X[rows]);scores=[]
   for j in range(X.shape[1]):
    vals=[]
    for s in range(4):
     x=X[rows].copy();x[:,j]=x[np.random.default_rng(seed*10000+offset+j*4+s).permutation(len(x)),j];vals.append(np.mean((base-pred(x))**2))
    scores.append(np.mean(vals))
   out.append(scores)
  return np.array(out)
 A,B=imp(ex,0),imp(te,5000);k=3;d=X.shape[1]
 def top(v):return np.argsort(-v,kind='stable')[:k]
 def indicators(I):
  z=np.zeros_like(I); np.put_along_axis(z,np.argsort(-I,axis=1,kind='stable')[:,:k],1,axis=1);return z
 za,zb=indicators(A),indicators(B)
 pa=np.array([za[labels==g].mean(0) for g in families]);pb=np.array([zb[labels==g].mean(0) for g in families]);sets=np.array(list(itertools.combinations(range(d),k))); train=pa[:,sets].sum(2)/k;test=pb[:,sets].sum(2)/k
 ai=int(np.flatnonzero(ids==anchor)[0]); methods={'anchor':top(A[ai]),'mean_importance':top(A.mean(0)),'instance_frequency':top(za.mean(0)),'family_frequency':top(pa.mean(0)),'robust':sets[np.argmax(train.min(0))]}
 out={}
 for m,s in methods.items():
  v=pb[:,s].sum(1)/k;out[m]={'selected':sorted(map(int,s)),'balanced_overlap':float(v.mean()),'worst_family_overlap':float(v.min())}
 return {'dataset':name,'seed':seed,'eligible':len(ids),'families':families.tolist(),'importance_rows':[len(ex),len(te)],'methods':out,'heldout_oracle_worst':float(test.min(0).max()),'heldout_oracle_balanced':float(test.mean(0).max())}
if __name__=='__main__':
 print(json.dumps([run(n,s) for n in ['diabetes','cancer'] for s in [11,22,33]],indent=2))

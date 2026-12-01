"""Exploratory common validation-risk-cap pilot, empirical marginal group PFI.
Protocol fixed before results. Not conditional PFI, population or clinical evidence.
"""
import json, hashlib
import numpy as np
import sklearn
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from itertools import combinations

SEED=2026
MARGIN=.001

def main():
    ds=load_breast_cancer(); X,y=ds.data,ds.target
    train,rest=train_test_split(np.arange(len(y)),test_size=.4,stratify=y,random_state=SEED)
    val,test=train_test_split(rest,test_size=.5,stratify=y[rest],random_state=SEED+1)
    names=[str(n).removeprefix('mean ') for n in ds.feature_names[:10]]
    groups=[[j,j+10,j+20] for j in range(10)]
    models=[]
    for c in [.01,.1,1,10,100]:
        models.append(('logistic',f'C={c}',make_pipeline(StandardScaler(),LogisticRegression(C=c,max_iter=5000,random_state=SEED))))
    for depth in [2,4,8,None]:
        models.append(('forest',f'depth={depth}',RandomForestClassifier(n_estimators=100,max_depth=depth,min_samples_leaf=2,random_state=SEED,n_jobs=1)))
    for depth in [1,2,3]:
        for n in [50,100]:
            models.append(('boosting',f'depth={depth},n={n}',GradientBoostingClassifier(n_estimators=n,max_depth=depth,learning_rate=.05,random_state=SEED)))
    def risk(model,ix):
        return float(np.mean((model.predict_proba(X[ix])[:,1]-y[ix])**2))
    def importance(model,ix,base):
        # Independent ordered donor pair including self; empirical product law exactly.
        a=X[ix]; b=y[ix]; n=len(ix)
        original=np.repeat(a,n,axis=0); target=np.repeat(b,n)
        values=[]
        for g in groups:
            donor=original.copy(); donor[:,g]=np.tile(a[:,g],(n,1))
            loss=np.mean((model.predict_proba(donor)[:,1]-target)**2)
            values.append(float(loss-base))
        return values
    rows=[]
    for family,config,model in models:
        model.fit(X[train],y[train]); rv,rt=risk(model,val),risk(model,test)
        rows.append(dict(family=family,config=config,val_risk=rv,test_risk=rt,val_pfi=importance(model,val,rv),test_pfi=importance(model,test,rt)))
    best=min(r['val_risk'] for r in rows)
    results=[]
    for rel in [.05,.10]:
        cap=best*(1+rel); eligible=[r for r in rows if r['val_risk']<=cap]; ref=[r for r in eligible if r['family']=='logistic']; expanded=[r for r in eligible if r['family']!='logistic']
        conflicts=[]; robust=[]
        if ref:
            for i,j in combinations(range(10),2):
                for sign in [1,-1]:
                    if not all(sign*(r['val_pfi'][i]-r['val_pfi'][j])>MARGIN for r in ref):continue
                    witnesses=[r for r in expanded if sign*(r['val_pfi'][i]-r['val_pfi'][j])<-MARGIN]
                    if witnesses:
                        entry=dict(pair=[names[i],names[j]],sign=sign,ref_min=min(sign*(r['val_pfi'][i]-r['val_pfi'][j]) for r in ref),witnesses=[dict(family=r['family'],config=r['config'],val_contrast=sign*(r['val_pfi'][i]-r['val_pfi'][j]),test_contrast=sign*(r['test_pfi'][i]-r['test_pfi'][j]),test_risk=r['test_risk']) for r in witnesses]); conflicts.append(entry)
                        if all(r['test_risk']<=cap and sign*(r['test_pfi'][i]-r['test_pfi'][j])>MARGIN for r in ref) and any(r['test_risk']<=cap and sign*(r['test_pfi'][i]-r['test_pfi'][j])<-MARGIN for r in witnesses):robust.append(entry)
        results.append(dict(relative=rel,cap=cap,eligible=[r['family']+'/'+r['config'] for r in eligible],ref_count=len(ref),expanded_count=len(expanded),validation_conflicts=conflicts,replicated_same_cap=robust))
    print(json.dumps(dict(sklearn=sklearn.__version__,numpy=np.__version__,data_sha256=hashlib.sha256(X.astype('<f8').tobytes()+y.astype('<i8').tobytes()).hexdigest(),split=[len(train),len(val),len(test)],margin=MARGIN,groups=names,rows=rows,results=results),indent=2))
if __name__=='__main__':main()

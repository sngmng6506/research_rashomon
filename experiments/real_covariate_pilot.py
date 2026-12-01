"""Locked v4.2 pilot: actual-label empirical laws and known-mean controls."""
import itertools
import json
from collections import Counter
import numpy as np
import sklearn
from sklearn.datasets import load_diabetes
from sklearn.model_selection import KFold

FEATURES = ['age', 'bmi', 'bp', 's5']
XGRID = np.array(list(itertools.product([-1., 1.], repeat=4)))
PAIRS = list(itertools.combinations(range(4), 2))
ADD = np.column_stack((np.ones(16), XGRID))
PAIR = np.column_stack((ADD, *[XGRID[:, i]*XGRID[:, j] for i,j in PAIRS]))

def ids(x):
    return ((x > 0) @ np.array([8,4,2,1])).astype(int)

def means(idx, y):
    n = np.bincount(idx, minlength=16)
    s = np.bincount(idx, weights=y, minlength=16)
    return np.divide(s,n,out=np.zeros(16),where=n>0)

def conditional(p, f, j):
    groups = np.delete(XGRID,j,axis=1)
    out = np.zeros(16)
    for i in range(16):
        mask = np.all(groups==groups[i],axis=1)
        mass = p[mask].sum()
        if mass>0: out[i] = p[mask] @ f[mask] / mass
    return out

def verdict(lo,hi):
    if lo>1e-9: return 'positive'
    if hi< -1e-9: return 'negative'
    if lo< -1e-9 and hi>1e-9: return 'conflict'
    return 'boundary'

def geometry(p,m,dicts):
    w=np.sqrt(p); z=w*m
    u=[conditional(p,m,j) for j in range(4)]
    spaces={}
    for name,D in dicts.items():
        Q,s,_=np.linalg.svd(w[:,None]*D,full_matrices=False)
        Q=Q[:,s>1e-10*max(1,s[0])]
        center=Q@(Q.T@z)
        spaces[name]=(Q,center,float(np.sum((z-center)**2)))
    gap=spaces['additive'][2]
    results=[]
    for tag,eps in [('fixed05',.05),('fixed10',.1),('fixed20',.2),('gap_plus05',gap+.05)]:
        for j,k in PAIRS:
            v=2*w*(u[k]-u[j]); row={'budget':tag,'epsilon':eps,'pair':FEATURES[j]+'>'+FEATURES[k]}
            for name,(Q,center,g) in spaces.items():
                if eps<g-1e-9: row[name]=None; continue
                mid=float(v@center); rad=np.sqrt(max(0,eps-g))*np.linalg.norm(Q.T@v)
                row[name]=[mid-rad,mid+rad,verdict(mid-rad,mid+rad)]
            C=p@(u[k]**2-u[j]**2); R=np.sqrt(p@((u[k]-u[j])**2))
            direct=[2*(C-np.sqrt(eps)*R),2*(C+np.sqrt(eps)*R)]
            assert np.allclose(row['full'][:2],direct,atol=1e-9)
            for name in dicts:
                if row[name] is not None:
                    assert row[name][0]>=direct[0]-1e-9 and row[name][1]<=direct[1]+1e-9
            A,W,F=row['additive'],row['completion'],row['full']
            if A is not None and W is not None:
                ae=max(abs(A[i]-F[i]) for i in (0,1)); we=max(abs(W[i]-F[i]) for i in (0,1))
                row['completion_recovery']=1-we/ae if ae>1e-9 else None
                assert we<=ae+1e-8
            results.append(row)
    return {'gaps':{n:g for n,(_,_,g) in spaces.items()},'ranks':{n:Q.shape[1] for n,(Q,_,_) in spaces.items()},'rows':results}

def run():
    data=load_diabetes(); X=data.data[:,[data.feature_names.index(f) for f in FEATURES]]; Y=data.target
    folds=[]; gate=Counter(); plugins=[]
    for fold,(tr,te) in enumerate(KFold(5,shuffle=True,random_state=20261205).split(X),1):
        med=np.median(X[tr],axis=0); train=ids(np.where(X[tr]>med,1.,-1.)); test=ids(np.where(X[te]>med,1.,-1.))
        y=(Y-Y[tr].mean())/Y[tr].std(); pt=np.bincount(train,minlength=16)/len(tr); p=np.bincount(test,minlength=16)/len(te)
        extra=np.column_stack([conditional(pt,XGRID[:,j],j) for j in range(4)])
        dicts={'additive':ADD,'pairwise':PAIR,'completion':np.column_stack((ADD,extra)),'full':np.eye(16)}
        preds={n:D@np.linalg.lstsq(D[train],y[tr],rcond=1e-10)[0] for n,D in dicts.items()}
        mses={n:float(np.mean((y[te]-q[test])**2)) for n,q in preds.items()}
        actual=geometry(p,means(test,y[te]),dicts); semi=geometry(p,preds['additive'],dicts)
        uhat=[conditional(pt,means(train,y[tr]),j)[test] for j in range(4)]
        for (j,k),r in zip(PAIRS,[r for r in actual['rows'] if r['budget']=='fixed10']):
            C=np.mean(2*y[te]*(uhat[k]-uhat[j])-uhat[k]**2+uhat[j]**2); R=np.sqrt(np.mean((uhat[k]-uhat[j])**2))
            est=2*(C-np.sqrt(.1)*R); r['direct_train_plugin_min']=float(est); plugins.append(abs(est-r['full'][0]))
            if (r['additive'] is not None and r['additive'][2] in ('positive','negative') and r['full'][2]=='conflict' and actual['gaps']['additive']<=.05+1e-9 and mses['additive']<=mses['full']+.05+1e-9): gate[r['pair']]+=1
        folds.append({'fold':fold,'n_train':len(tr),'n_test':len(te),'occupied_train':int(np.count_nonzero(pt)),'occupied_test':int(np.count_nonzero(p)),'min_nonempty_test_count':int(np.min(np.bincount(test,minlength=16)[p>0])),'mse':mses,'actual':actual,'semi':semi})
    summary={}
    for arm in ['actual','semi']:
        summary[arm]={}
        for tag in ['fixed05','fixed10','fixed20','gap_plus05']:
            rows=[r for f in folds for r in f[arm]['rows'] if r['budget']==tag]
            failures=[r for r in rows if r['additive'] is not None and r['additive'][2] in ('positive','negative') and r['full'][2]=='conflict']
            summary[arm][tag]={'queries':len(rows),'additive_feasible':sum(r['additive'] is not None for r in rows),'false_consensus':len(failures),'completed_conflict':sum(r['completion'][2]=='conflict' for r in failures),'mean_recovery':float(np.mean([r['completion_recovery'] for r in failures])) if failures else None}
    return {'sklearn':sklearn.__version__,'numpy':np.__version__,'features':FEATURES,'seed':20261205,'gate_counts':dict(gate),'gate_pass':any(v>=3 for v in gate.values()),'plugin_mae':float(np.mean(plugins)),'summary':summary,'folds':folds}

if __name__=='__main__':
    print(json.dumps(run(),indent=2))

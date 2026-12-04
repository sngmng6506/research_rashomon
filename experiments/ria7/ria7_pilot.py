import json, sys, time, itertools
from pathlib import Path
import numpy as np
import statsmodels.datasets as ds
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import SplineTransformer, StandardScaler
from sklearn.inspection import permutation_importance
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).parent
SEED=61207

def datasets():
    d=ds.randhie.load_pandas()
    yield 'randhie',np.asarray(d.exog,float),np.asarray(d.endog,float),list(d.exog_name)
    d=ds.star98.load_pandas(); names=['LOWINC','AVYRSEXP','AVSALK','PERSPENK','PTRATIO','PCTAF','PCTCHRT','PCTYRRND']
    a=np.asarray(d.endog,float)
    yield 'star98',np.asarray(d.exog[names],float),a[:,0]/a.sum(1),names
    d=ds.ccard.load_pandas(); names=['AGE','INCOME','OWNRENT']
    yield 'ccard',np.asarray(d.exog[names],float),np.asarray(d.endog,float),names

def fit_tree(x,y):
    return ExtraTreesRegressor(n_estimators=48,min_samples_leaf=8,random_state=SEED,n_jobs=1).fit(x,y)

def rank(v): return np.argsort(np.argsort(-np.asarray(v),kind='stable'),kind='stable')

def prepare():
    packets={}
    for name,X,y,names in datasets():
        rng=np.random.default_rng(SEED); perm=rng.permutation(len(y)); n=len(y); a,b,c=perm[:int(n*.6)],perm[int(n*.6):int(n*.8)],perm[int(n*.8):]
        # Preprocessing fitted on train only; target unit standardized for numerical comparability.
        sc=StandardScaler().fit(X[a]); X=sc.transform(X); y=(y-y[a].mean())/y[a].std()
        xa,xb,xc=X[a],X[b],X[c]; ya,yb,yc=y[a],y[b],y[c]; p=len(names)
        linear=Ridge(alpha=10).fit(xa,ya)
        spl=SplineTransformer(n_knots=4,degree=2,include_bias=False).fit(xa); B=spl.transform(xa); gam=Ridge(alpha=10).fit(B,ya); width=B.shape[1]//p
        tree=fit_tree(xa,ya)
        reports=np.array([rank(abs(linear.coef_)),rank([np.std(B[:,j*width:(j+1)*width]@gam.coef_[j*width:(j+1)*width]) for j in range(p)]),rank(permutation_importance(tree,xb,yb,n_repeats=3,random_state=SEED,n_jobs=1,scoring='neg_mean_squared_error').importances_mean)])
        init=np.argsort(reports.mean(0),kind='stable'); cheap=[]
        for j in range(p):
            keep=np.arange(p)!=j; h=Ridge(alpha=10).fit(xa[:,keep],ya); cheap.append(float(np.mean((yb-h.predict(xb[:,keep]))**2)))
        # One packet per adjacent pair of the initial consensus; no test information.
        pairs=list(zip(init[:-1],init[1:])); features=[]
        for j in range(p):
            features.append(dict(name=names[j],ranks=(reports[:,j]+1).tolist(),cheap_rank=int(rank(cheap)[j]+1)))
        cand=[]
        for k,(i,j) in enumerate(pairs):
            cand.append(dict(id=k,above=names[i],below=names[j],disagree=int(sum(reports[:,j]<reports[:,i])),cheap_reverse_gap=round(cheap[j]-cheap[i],8)))
        packets[name]=dict(n_fit=len(a),n_diagnostic=len(b),n_eval=len(c),features=features,initial=[names[i] for i in init],pairs=cand)
        np.savez(ROOT/f'{name}.npz',xa=xa,ya=ya,xc=xc,yc=yc,init=init,pairs=np.array(pairs),cheap=np.array(cheap),reports=reports,names=np.array(names))
    (ROOT/'packets.json').write_text(json.dumps(packets,indent=2)); print(json.dumps(packets,indent=2))

def evaluate():
    packets=json.loads((ROOT/'packets.json').read_text()); choices=json.loads((ROOT/'choices.json').read_text())
    results={}
    for name in packets:
        z=np.load(ROOT/f'{name}.npz'); xa,ya,xc,yc,init,pairs,cheap,reports=[z[k] for k in ('xa','ya','xc','yc','init','pairs','cheap','reports')]; p=xa.shape[1]
        # Fit the complete fixed-family reference AFTER choices are saved. No evaluation data used to select pairs.
        risk=[]; times=[]
        for j in range(p):
            keep=np.arange(p)!=j;t=time.perf_counter(); m=fit_tree(xa[:,keep],ya); pred=m.predict(xc[:,keep]); times.append(time.perf_counter()-t);risk.append(float(np.mean((yc-pred)**2)))
        risk=np.asarray(risk); truth=rank(risk); wrong=np.array([risk[j]>risk[i] for i,j in pairs])
        initerr=sum(truth[i]>truth[j] for i,j in itertools.combinations(init,2))
        def score(sel):
            edges={(int(pairs[k,1]),int(pairs[k,0])) for k in sel if wrong[k]}; order=list(init); swaps=0
            while True:
                for j in range(p-1):
                    if (order[j+1],order[j]) in edges:
                        order[j],order[j+1]=order[j+1],order[j];swaps+=1;break
                else: break
            err=sum(truth[i]>truth[j] for i,j in itertools.combinations(order,2))
            assert initerr-err==swaps
            needed=set(int(x) for k in sel for x in pairs[k]); return [int(sum(wrong[list(sel)])),int(swaps),int(err),len(needed),float(sum(times[j] for j in needed))]
        disagreement=sorted(range(len(pairs)),key=lambda k:(-sum(reports[:,pairs[k,1]]<reports[:,pairs[k,0]]),k)); statistical=sorted(range(len(pairs)),key=lambda k:(-(cheap[pairs[k,1]]-cheap[pairs[k,0]]),k))
        sel=choices[name];assert len(sel)==len(pairs) and set(sel)==set(range(len(pairs)))
        rows={}
        for k in (1,min(2,len(pairs))):
            random=np.array([score(s) for s in itertools.combinations(range(len(pairs)),k)]).mean(0).tolist()
            rows[str(k)]={'llm':score(sel[:k]),'disagreement':score(disagreement[:k]),'cheap_ridge':score(statistical[:k]),'random_expected':random}
        results[name]={'initial_error':int(initerr),'reference':z['names'][np.argsort(truth)].tolist(),'reversed_adjacent_ids':np.flatnonzero(wrong).tolist(),'all_refit_seconds':sum(times),'risks':risk.tolist(),'rows':rows,'baseline_orders':{'disagreement':disagreement,'cheap_ridge':statistical}}
    (ROOT/'results.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))

if __name__=='__main__':
    with threadpool_limits(limits=1):
        {'prepare':prepare,'evaluate':evaluate}[sys.argv[1]]()

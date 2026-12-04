import itertools as it, json, sys, time
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.preprocessing import SplineTransformer
from sklearn.inspection import permutation_importance
from threadpoolctl import threadpool_limits

def rank(s): return np.argsort(np.argsort(-np.asarray(s),kind='stable'))
def tree(x,y): return ExtraTreesRegressor(n_estimators=12,min_samples_leaf=5,random_state=61210,n_jobs=1).fit(x,y)
def rnd(x,d): return float(f'{x:.{d}g}')
def rounded(x,d):
    if isinstance(x,float): return rnd(x,d)
    if isinstance(x,dict): return {k:rounded(v,d) for k,v in x.items()}
    if isinstance(x,list): return [rounded(v,d) for v in x]
    return x

def task(f,p,n,seed):
    rng=np.random.default_rng(seed); b=rng.uniform(.08,.8,p)*rng.choice([-1,1],p); C=.6**np.abs(np.arange(p)[:,None]-np.arange(p)); pairs=np.array(list(it.combinations(range(p),2))); ix=rng.choice(len(pairs),p//2,replace=False); a=rng.uniform(.6,1.4,len(ix))*rng.choice([-1,1],len(ix)); J=b*b
    if f=='gaussian': J=J/np.diag(np.linalg.inv(C))
    if f=='interaction':
        for k,v in zip(ix,a): J[pairs[k]]+=v*v
    def sample():
        X=rng.multivariate_normal(np.zeros(p),C,size=n) if f=='gaussian' else rng.choice([-1.,1.],size=(n,p)); y=X@b
        if f=='interaction':
            for k,v in zip(ix,a): i,j=pairs[k];y+=v*X[:,i]*X[:,j]
        return X,y+rng.normal(0,.5,n)
    X,y=sample();Z,t=sample(); ids=[f'F{i:02}' for i in range(p)]; L={};S={};times={}
    st=time.perf_counter();lin=Ridge(alpha=1).fit(X,y);spl=SplineTransformer(n_knots=3,degree=2,include_bias=False).fit(X);A=spl.transform(X);gam=Ridge(alpha=1).fit(A,y);w=A.shape[1]//p;rf=tree(X,y);R=np.array([rank(abs(lin.coef_)),rank([np.std(A[:,j*w:(j+1)*w]@gam.coef_[j*w:(j+1)*w]) for j in range(p)]),rank(permutation_importance(rf,Z,t,n_repeats=2,random_state=seed,scoring='neg_mean_squared_error').importances_mean)]);init=np.argsort(R.mean(0),kind='stable');L[1]={'initial':[ids[i] for i in init],'reports':dict(zip(ids,R.T.tolist())),'n_fit':n,'n_diagnostic':n};times[1]=time.perf_counter()-st
    st=time.perf_counter();S[2]=((Z-Z.mean(0)).T@(t-t.mean())/n)**2;L[2]={'marginal':{ids[i]:[float(Z[:,i].mean()),float(Z[:,i].std()),*np.quantile(Z[:,i],[.1,.5,.9]).tolist(),float(S[2][i])] for i in range(p)}};times[2]=time.perf_counter()-st
    st=time.perf_counter();S[3]=np.array([np.mean((t-Ridge(alpha=1).fit(np.delete(X,j,1),y).predict(np.delete(Z,j,1)))**2) for j in range(p)]);L[3]={'linear_risk':dict(zip(ids,S[3].tolist())),'covariance':np.cov(Z,rowvar=False).tolist(),'residual_cov':(Z.T@(t-lin.predict(Z))/n).tolist()};times[3]=time.perf_counter()-st
    st=time.perf_counter();B=np.column_stack([X,X[:,pairs[:,0]]*X[:,pairs[:,1]]]);D=np.column_stack([Z,Z[:,pairs[:,0]]*Z[:,pairs[:,1]]]);mu=B.mean(0);B-=mu;D-=mu;H=np.linalg.solve(B.T@B+np.eye(B.shape[1]),np.eye(B.shape[1]));be=H@B.T@(y-y.mean());risk=[]
    for j in range(p):
        g=np.r_[j,p+np.flatnonzero((pairs==j).any(1))];c=be-H[:,g]@np.linalg.solve(H[np.ix_(g,g)],be[g]);risk.append(float(np.mean((t-y.mean()-D@c)**2)))
    S[4]=np.array(risk);L[4]={'quadratic_risk':dict(zip(ids,risk))};times[4]=time.perf_counter()-st
    st=time.perf_counter();risk=[];se=[]
    for j in range(p):
        loss=(t-tree(np.delete(X,j,1),y).predict(np.delete(Z,j,1)))**2;risk.append(float(loss.mean()));se.append(float(loss.std(ddof=1)/np.sqrt(n)))
    S[5]=np.array(risk);L[5]={'tree_risk':dict(zip(ids,risk)),'marginal_risk_se':dict(zip(ids,se))};times[5]=time.perf_counter()-st
    masks=np.array([sum(1<<j for j in s) for s in it.combinations(range(p),4)],dtype=np.int64);rel=[]
    for u in range(p):
        for v in range(u+1,min(p,u+4)):
            i,j=init[u],init[v];mask=sum(1<<int(k) for k in init[u:v+1]);rel.append((i,j,(masks&mask)==mask))
    def eval_(s):
        oracle=np.zeros(len(masks));pred=np.zeros(len(masks));actual=np.zeros(len(masks))
        for i,j,ok in rel:
            rev=J[i]<J[j];oracle+=ok*rev
            if s is None: pred+=ok*np.mean(R[:,i]>R[:,j]);continue
            # Stable ties preserve initial order. Sorting only evaluated blocks.
            flip=s[i]<s[j];pred+=ok*flip;actual+=ok*flip*(1 if rev else -1)
        k=np.argmax(pred);return [float(oracle[k]),None if s is None else float(actual[k]),float(oracle.max()),float(oracle.mean())]
    result={'L1':eval_(None)}
    for l,s in S.items():
        for d in (2,4,8):result[f'L{l}_{d}']=eval_(np.array([rnd(v,d) for v in s]))
    nested={};cum={};sizes={}
    for l in range(1,6):
        cum.update(L[l]);nested[str(l)]={str(d):rounded(cum,d) for d in (2,4,8)};sizes[str(l)]={str(d):len(json.dumps(nested[str(l)][str(d)],separators=(',',':')).encode()) for d in (2,4,8)}
    meta={'target':'numeric response','descriptions':{i:f'synthetic coordinate {i}; '+('continuous' if f=='gaussian' else 'binary signed') for i in ids}};wrong={'target':meta['target'],'descriptions':{i:meta['descriptions'][ids[(j+1)%p]] for j,i in enumerate(ids)}};A=nested['1']['8'];C=nested['3']['8'];arms={'A':A,'B':{**A,'semantics':meta},'C':C,'D':{**C,'semantics':meta},'E':{**C,'semantics':wrong}};assert {k:v for k,v in arms['D'].items() if k!='semantics'}==C;assert all(meta['descriptions'][i]!=wrong['descriptions'][i] for i in ids)
    return {'family':f,'p':p,'n':n,'initial_errors':int(sum(J[i]<J[j] for i,j in it.combinations(init,2))),'result':result,'seconds':times,'bytes':sizes},{'levels':nested,'arms':arms},dict(zip(ids,J.tolist()))

def main(root):
    root.mkdir(parents=True,exist_ok=True);rows=[];packets={};truth={}
    for k,(f,p,n) in enumerate(it.product(('additive','interaction','gaussian'),(10,30),(256,1024))):
        r,packet,J=task(f,p,n,61210+k);key=f'T{k:02}';rows.append(r);packets[key]=packet;truth[key]=J;print(key,f,p,n,r['initial_errors'],flush=True)
    for name,data in [('packets.json',packets),('reference.json',truth),('results.json',rows)]: (root/name).write_text(json.dumps(data,allow_nan=False,separators=(',',':')))
    print('tasks',len(rows),'initial errors',sum(r['initial_errors'] for r in rows));
    for key in rows[0]['result']:print(key,'oracle',sum(r['result'][key][0] for r in rows),'actual',None if key=='L1' else sum(r['result'][key][1] for r in rows))
    print('max/random',sum(r['result']['L1'][2] for r in rows),sum(r['result']['L1'][3] for r in rows));print('bytes',{l:{d:round(np.mean([r['bytes'][l][d] for r in rows])) for d in ('2','4','8')} for l in ('1','2','3','4','5')});print('seconds',{l:round(sum(r['seconds'][l] for r in rows),3) for l in range(1,6)})
if __name__=='__main__':
    with threadpool_limits(limits=1):main(Path(sys.argv[1]))

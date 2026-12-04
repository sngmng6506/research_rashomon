import itertools as it
import json
import sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.inspection import permutation_importance
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits

P,N=10,256
S=[s for d in range(1,5) for s in it.combinations(range(P),d)]
D=np.array([len(s) for s in S]); I=np.array([[j in s for s in S] for j in range(P)],float)
K2=int(sum(D<=2)); K3=int(sum(D<=3)); ARMS=('R','E2','RE2','E3','RE3')

def task(seed,f):
    rng=np.random.default_rng(seed);c=np.zeros(len(S));c[:P]=rng.normal(0,.4,P)
    for d in ([],[2],[3],[2,3],[4])[f]:
        c[rng.choice(np.flatnonzero(D==d),5,replace=False)]=rng.normal(0,1,5)
    J=I@(c*c)
    def sample():
        x=rng.choice([-1.,1.],(N,P)); b=np.column_stack([x[:,s].prod(1) for s in S]);return x,b,b@c+rng.normal(0,.5,N)
    x,a,y=sample();z,b,t=sample();lin=Ridge(alpha=1).fit(x,y);quad=Ridge(alpha=1).fit(a[:,:K2],y)
    tree=ExtraTreesRegressor(n_estimators=32,min_samples_leaf=5,random_state=seed,n_jobs=1).fit(x,y)
    scores=np.array([abs(lin.coef_),I[:,:K2]@quad.coef_**2,permutation_importance(tree,z,t,n_repeats=2,random_state=seed,n_jobs=1,scoring='neg_mean_squared_error').importances_mean])
    R=np.array([rankdata(-v,method='average') for v in scores]).T/P
    v=b[:,:K3]*t[:,None]; raw=(v.sum(0)**2-(v*v).sum(0))/(N*(N-1))
    E=np.array([I[:,:K3]@(raw*(D[:K3]<=d))/np.mean(t*t) for d in (1,2,3)]).T
    assert len(set(J))==P
    ix=rng.permutation(P); return np.round(R[ix],8),np.round(E[ix],8),J[ix],scores[:,ix]

def arm(R,E,k):
    if k=='R':return R
    a=E[:,:int(k[-1])];return np.c_[R,a] if k.startswith('R') else a

def pairs(A,J):
    ij=[(i,j) for i in range(P) for j in range(P) if i!=j]
    return np.array([np.r_[A[i],A[j],A[i]-A[j]] for i,j in ij]),np.array([J[i]>J[j] for i,j in ij]),ij

def order(q):
    # q[i,j] is estimated probability i precedes j. Add last element j.
    p=len(q);dp=np.full(1<<p,np.inf);dp[0]=0;last=np.full(1<<p,-1,int)
    for s in range(1,1<<p):
        for j in range(p):
            if not s>>j&1:continue
            u=s^(1<<j);v=dp[u]+sum(1-q[i,j] for i in range(p) if u>>i&1)
            if v<dp[s]:dp[s]=v;last[s]=j
    s=(1<<p)-1;out=[]
    while s:
        j=int(last[s]);out.append(j);s^=1<<j
    return out[::-1]

def error(a,J):return sum(J[i]<J[j] for i,j in it.combinations(a,2))
def cost(a,q):return sum(1-q[i,j] for i,j in it.combinations(a,2))
def metrics(a,b,J,raw):
    pos={i:k for k,i in enumerate(a)};prev={i:k for k,i in enumerate(b)};m=[0,0,0,0]
    for i,j in it.combinations(range(P),2):
        good=(J[i]>J[j]);old=(prev[i]<prev[j]);new=(pos[i]<pos[j]);s=np.sign(raw[:,i]-raw[:,j]);group=0 if np.all(s>0) or np.all(s<0) else 2
        if old!=good and new==good:m[group]+=1
        if old==good and new!=good:m[group+1]+=1
    e=int(error(a,J));assert error(b,J)-e==m[0]-m[1]+m[2]-m[3];return [e,*m]

def validate(raw):
    a=json.loads(raw)
    ids=[f'F{i:02d}' for i in range(P)]
    if not isinstance(a,list) or not all(isinstance(v,str) for v in a) or len(a)!=P or set(a)!=set(ids):raise ValueError('expected a full permutation')
    return [ids.index(v) for v in a]

def main(dest):
    assert validate(json.dumps([f'F{i:02d}' for i in range(P)]))==list(range(P))
    for bad in ('[]','{}',json.dumps(['F00']*P),json.dumps([f'F{i:02d}' for i in range(1,P+1)])):
        try:validate(bad)
        except ValueError:pass
        else:raise AssertionError('invalid permutation accepted')
    rng=np.random.default_rng(18000)
    for _ in range(12):
        q=rng.random((5,5));q=(q+1-q.T)/2
        assert np.isclose(cost(order(q),q),min(cost(a,q) for a in it.permutations(range(5))))
    train=[task(108000+100*f+k,f) for f in range(3) for k in range(20)]
    models={}
    for k in ARMS:
        blocks=[pairs(arm(R,E,k),J) for R,E,J,_ in train];models[k]=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=1000)).fit(np.concatenate([b[0] for b in blocks]),np.concatenate([b[1] for b in blocks]))
    totals={};prompts=[];ref=[]
    for f in range(5):
        sums={}
        for k in range(20,30):
            R,E,J,raw=task(108000+100*f+k,f);base=np.argsort(R.mean(1),kind='stable').tolist();tid=f'T{len(ref):03d}'
            preds={'Borda':base,'U2':np.argsort(-E[:,1],kind='stable').tolist(),'U3':np.argsort(-E[:,2],kind='stable').tolist()}
            for name in ARMS:
                A=arm(R,E,name);a,_,ij=pairs(A,J);prob=models[name].predict_proba(a)[:,1];q=np.zeros((P,P))
                for (i,j),v in zip(ij,prob):q[i,j]=v
                q=(q+1-q.T)/2;preds[name]=order(q)
                rows=[dict(id=f'F{i:02d}',values=A[i].tolist()) for i in range(P)]
                fields=(['linear Ridge rank / p','quadratic Ridge energy rank / p','ExtraTrees permutation rank / p'] if name.startswith('R') else [])+([f'cumulative Walsh U energy through order {d} / mean Y^2' for d in range(1,int(name[-1])+1)] if 'E' in name else [])
                prompts.append(dict(task=tid,arm=name,input=dict(p=P,n_fit=N,n_diagnostic=N,fields=fields,features=rows, instruction='Return only a JSON array of all feature IDs exactly once, in descending intrinsic predictive importance. Inputs are independent uniform signs. Target J_i=E[(E[Y|X]-E[Y|X_without_i])^2]. Smaller report rank is higher; energies are noisy and may be negative; higher-order terms may be omitted.')))
            result={name:metrics(a,base,J,raw) for name,a in preds.items()}
            for name,v in result.items():sums[name]=sums.get(name,np.zeros(5,dtype=int))+v
            ref.append(dict(task=tid,family=f,truth=np.argsort(-J).tolist(),baseline=base,metrics=result))
        totals[f]={name:v.tolist() for name,v in sums.items()}
    dest.mkdir(parents=True,exist_ok=True)
    for name,obj in [('prompts',prompts),('reference',ref),('totals',totals)]: (dest/(name+'.json')).write_text(json.dumps(obj,indent=2,allow_nan=False))
    print(json.dumps(totals)); print('totals', {name:np.sum([v[name] for v in totals.values()],axis=0).tolist() for name in totals[0]}); print('DP tests 12; permutation tests 5; metric identity checks',len(ref)*len(totals[0]))

if __name__=='__main__':
    with threadpool_limits(limits=1):main(Path(sys.argv[1]))

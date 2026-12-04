import itertools as it
import json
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
K2=int(sum(D<=2)); K3=int(sum(D<=3))

def basis(x): return np.column_stack([x[:,s].prod(1) for s in S])
def energy(z):
    n=len(z)
    return (z.sum(0)**2-(z*z).sum(0))/(n*(n-1))

def task(seed,f):
    rng=np.random.default_rng(seed); c=np.zeros(len(S)); c[:P]=rng.normal(0,.4,P)
    for d in ([[],[2],[3],[2,3],[4]][f]):
        c[rng.choice(np.flatnonzero(D==d),5,replace=False)]=rng.normal(0,1,5)
    J=I@(c*c)
    def sample():
        x=rng.choice([-1.,1.],(N,P)); z=basis(x); return x,z,z@c+rng.normal(0,.5,N)
    x,a,y=sample(); z,b,t=sample()
    lin=Ridge(alpha=1).fit(x,y); quad=Ridge(alpha=1).fit(a[:,:K2],y)
    tree=ExtraTreesRegressor(n_estimators=32,min_samples_leaf=5,random_state=seed,n_jobs=1).fit(x,y)
    scores=np.array([abs(lin.coef_),I[:,:K2]@(quad.coef_**2),permutation_importance(tree,z,t,n_repeats=2,random_state=seed,n_jobs=1,scoring='neg_mean_squared_error').importances_mean])
    ranks=np.array([rankdata(-v,method='average') for v in scores])/P
    scale=max(np.mean(t*t),1e-12); raw=energy(b[:,:K3]*t[:,None]); anchor=np.r_[quad.coef_,np.zeros(K3-K2)]
    res=energy((t-quad.predict(b[:,:K2]))[:,None]*b[:,:K3]+anchor)
    q=np.array([I[:,:K3]@(raw*(D[:K3]<=d))/scale for d in (1,2,3)])
    qr=I[:,:K3]@res/scale
    rd=Ridge(alpha=1).fit(b[:,:K3],t); qfit=I[:,:K3]@(rd.coef_**2)/scale
    rows=[]
    for i,j in it.combinations(range(P),2):
        s=np.sign(scores[:,i]-scores[:,j])
        if not (np.all(s>0) or np.all(s<0)) or J[i]==J[j]:continue
        if s[0]<0:i,j=j,i
        R=np.r_[ranks[:,i],ranks[:,j],ranks[:,j]-ranks[:,i]]
        E=np.array([[v[i],v[j],v[j]-v[i]] for v in q]).ravel()
        rows.append((R,E,int(J[i]<J[j]),[q[1,j]>q[1,i],q[2,j]>q[2,i],qr[j]>qr[i],qfit[j]>qfit[i]]))
    return rows

def unpack(rows):
    return np.stack([r[0] for r in rows]),np.stack([r[1] for r in rows]),np.array([r[2] for r in rows]),np.array([r[3] for r in rows])

def features(R,E):return {'R':R,'E2':E[:,:6],'RE2':np.c_[R,E[:,:6]],'E3':E,'RE3':np.c_[R,E]}
def main():
    # Independent draws: 60 development; 60 same-family + 40 shifted tests.
    train=[r for f in range(3) for k in range(20) for r in task(83000+100*f+k,f)]
    R,E,y,_=unpack(train); models={k:make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=1000)).fit(v,y) for k,v in features(R,E).items()}
    result={}
    for f in range(5):
        counts={}; bs={}; diffs=[]; tasks=0
        for k in range(20,40):
            rows=task(83000+100*f+k,f)
            if not rows:continue
            tasks+=1; R,E,y,direct=unpack(rows); probs={k:models[k].predict_proba(v)[:,1] for k,v in features(R,E).items()}
            methods={'keep':np.zeros(len(y),bool),**dict(zip(['U2','U3','resU3','ridge3'],direct.T))}
            for name,v in probs.items():
                bs.setdefault(name,[]).append(float(np.mean((v-y)**2)))
                for th in (.5,.8):methods[f'{name}_{th}']=v>=th
            diffs.append(bs['RE3'][-1]-bs['E3'][-1])
            for name,a in methods.items():
                hit=int(np.sum(a&(y==1))); false=int(np.sum(a&(y==0)))
                counts[name]=counts.get(name,np.zeros(4,dtype=int))+[len(y),int(y.sum()),hit,false]
        result[str(f)]={'tasks':tasks,'counts':{k:v.tolist() for k,v in counts.items()},'macro_brier':{k:float(np.mean(v)) for k,v in bs.items()},'RE3_minus_E3_brier':float(np.mean(diffs)),'paired_diffs':diffs}
    # Exact all-pair identity on small integer array; known orthogonal coefficients.
    a=np.arange(20).reshape(5,4); expected=np.mean([a[i]*a[j] for i,j in it.combinations(range(5),2)],axis=0)
    assert np.allclose(energy(a),expected)
    cube=basis(np.array(list(it.product([-1.,1.],repeat=P)))); assert np.array_equal(cube.T@cube,np.eye(len(S))*2**P)
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    with threadpool_limits(limits=1):main()

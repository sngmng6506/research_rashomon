import itertools as it
import json
import numpy as np
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.inspection import permutation_importance
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

P=10
N=256
PAIRS=list(it.combinations(range(P),2))
TRIPLES=list(it.combinations(range(P),3))
A=[(i,) for i in range(P)]+PAIRS
INC=np.array([[i in s for s in A] for i in range(P)],float)

def basis(x,sets): return np.column_stack([x[:,s].prod(1) for s in sets])
def ranks(v): return np.argsort(np.argsort(-np.asarray(v),kind='stable'),kind='stable')

def task(seed,family):
    rng=np.random.default_rng(seed)
    sets=A+TRIPLES
    coef=np.zeros(len(sets));coef[:P]=rng.normal(0,.4,P)
    if family>0:
        idx=rng.choice(np.arange(P,len(A)) if family==1 else np.arange(len(A),len(sets)),5,replace=False)
        coef[idx]=rng.normal(0,1,5)
    truth=np.array([[i in s for s in sets] for i in range(P)])@coef**2
    # Independent training and diagnostic observations.
    def sample():
        x=rng.choice([-1.,1.],(N,P));y=basis(x,sets)@coef+rng.normal(0,.5,N)
        return x,y
    x,y=sample();z,t=sample();xx=basis(x,A);zz=basis(z,A)
    lin=Ridge(alpha=1).fit(x,y);quad=Ridge(alpha=1).fit(xx,y)
    tree=ExtraTreesRegressor(n_estimators=32,min_samples_leaf=5,random_state=seed,n_jobs=1).fit(x,y)
    rr=np.array([ranks(abs(lin.coef_)),ranks(INC@quad.coef_**2),ranks(permutation_importance(tree,z,t,n_repeats=2,random_state=seed,n_jobs=1,scoring='neg_mean_squared_error').importances_mean)])
    # Cross-half products estimate squared orthogonal moments without positive square bias.
    c1=zz[:N//2].T@t[:N//2]/(N//2);c2=zz[N//2:].T@t[N//2:]/(N//2)
    scale=max(np.mean(t*t),1e-12);q1=INC[:,:P]@(c1[:P]*c2[:P])/scale;q2=INC@(c1*c2)/scale
    qnaive=INC@((c1+c2)/2)**2/scale
    rows=[]
    for a,b in PAIRS:
        s=np.sign(rr[:,b]-rr[:,a])
        if not np.all(s==s[0]):continue
        i,j=(a,b) if s[0]>0 else (b,a)
        target=int(truth[i]<truth[j])
        R=np.r_[rr[:,j]-rr[:,i],rr[:,i],rr[:,j]]/P
        E=np.array([q1[i],q1[j],q2[i],q2[j],q1[j]-q1[i],q2[j]-q2[i],qnaive[j]-qnaive[i]])
        rows.append((R,E,target,int(q2[j]>q2[i])))
    return rows

def stats(y,flip):
    a=int(np.sum((y==1)&flip));b=int(np.sum((y==0)&flip));return [len(y),int(y.sum()),a,b,a-b]

def main():
    train=[];test=[]
    for f in range(3):
        for k in range(40):
            rows=task(72000+100*f+k,f)
            (train if k<20 else test).append((f,rows))
    def unpack(tasks):
        rows=[row for _,rs in tasks for row in rs];return np.stack([r[0] for r in rows]),np.stack([r[1] for r in rows]),np.array([r[2] for r in rows])
    R,E,y=unpack(train);print('train',len(y),int(y.sum()))
    models={}
    for name,features in [('R',R),('E',E),('RE',np.c_[R,E])]:
        models[name]=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=1000)).fit(features,y)
    total={}; byfamily={}; losses={}; diffs=[]
    for f,rows in test:
        R,E,y=unpack([(f,rows)]);probs={k:m.predict_proba(v)[:,1] for (k,m),v in zip(models.items(),[R,E,np.c_[R,E]])}
        methods={'keep':np.zeros(len(y),bool),'moment':np.array([r[3] for r in rows],bool)}
        for k,v in probs.items():
            losses.setdefault(k,[]).append(float(np.mean((v-y)**2)))
            for threshold in (.5,.8):methods[k+str(threshold)]=v>=threshold
        diffs.append(float(np.mean((probs['RE']-y)**2-(probs['E']-y)**2)))
        for k,v in methods.items():
            a=np.array(stats(y,v));total[k]=total.get(k,0)+a;byfamily.setdefault(f,{});byfamily[f][k]=byfamily[f].get(k,0)+a
    print('total',json.dumps({k:v.tolist() for k,v in total.items()}))
    print('family',json.dumps({f:{k:v.tolist() for k,v in d.items()} for f,d in byfamily.items()}))
    print('macro brier', {k:float(np.mean(v)) for k,v in losses.items()});print('paired task brier RE-E',np.mean(diffs), 'se',np.std(diffs,ddof=1)/np.sqrt(len(diffs)))

if __name__=='__main__':
    with threadpool_limits(limits=1):main()

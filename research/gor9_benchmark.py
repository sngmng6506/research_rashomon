"""GOR-9 exploratory benchmarks.
Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python research/gor9_benchmark.py
Known uniform iid inputs; only N true function evaluations per learner.
Output JSON lines: means by case; no confidence certificate.
"""
import numpy as np, time, json
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.metrics.pairwise import euclidean_distances
from scipy.special import eval_legendre
from threadpoolctl import threadpool_limits
threadpool_limits(1)
rng=np.random.default_rng(6909)
def make(kind,d):
    p=rng.permutation(d)
    if kind=='G':
        v=np.empty(d); v[p]=np.geomspace(.25,.25/d,d); v*=min(1,2/v.sum()); w=np.sqrt(3*v)
        def f(x):return np.prod(1+w*(4*np.abs(x-.5)-1),axis=1)
        return f,v*np.prod(1+v)/(1+v),None
    ids=p[:12].reshape(4,3); weights=np.array([1,.73,.51,.29]); a=7.; b=.1
    def f(x):
        z=(2*x[:,ids]-1)*np.pi
        return (np.sin(z[:,:,0])+a*np.sin(z[:,:,1])**2+b*z[:,:,2]**4*np.sin(z[:,:,0]))@weights
    J=np.array([.5*(1+2*b*np.pi**4/5+b*b*np.pi**8/9),a*a/8,.5*b*b*np.pi**8*(1/9-1/25)])
    truth=np.zeros(d);truth[ids.ravel()]=(weights[:,None]**2*J).ravel()
    return f,truth,ids[:,2]
def scores(X,y,kind,seed):
    n,d=X.shape; t=2*X-1; z=y-y.mean(); out={}
    st=time.perf_counter(); out['linear']=(t.T@z/n)**2,time.perf_counter()-st
    st=time.perf_counter(); out['additive4']=sum((np.sqrt(2*k+1)*eval_legendre(k,t).T@z/n)**2 for k in range(1,5)),time.perf_counter()-st
    st=time.perf_counter(); m=min(128,n//4); A=X[:m]; B=X[m:]; D=euclidean_distances(A,B,squared=True); yb=y[m:]; s=[]
    for i in range(d):
        dist=D-(A[:,i,None]-B[None,:,i])**2
        ix=np.argpartition(dist,9,axis=1)[:,:10]; s.append(np.mean((y[:m]-yb[ix].mean(1))**2))
    out['knn']=np.array(s),time.perf_counter()-st
    st=time.perf_counter(); model=ExtraTreesRegressor(n_estimators=16,min_samples_leaf=3,max_features=1.,random_state=seed,n_jobs=1).fit(X,y)
    rr=np.random.default_rng(seed); U=rr.random((128,d)); V=rr.random((128,d)); a=model.predict(U); s=[]
    for i in range(d):
        C=U.copy(); C[:,i]=V[:,i]; s.append(np.mean((a-model.predict(C))**2)/2)
    out['trees']=np.array(s),time.perf_counter()-st
    if kind=='G':
        st=time.perf_counter(); out['G_known_basis']=(np.sqrt(3)*(4*np.abs(X-.5)-1).T@y/n)**2,time.perf_counter()-st
        st=time.perf_counter(); out['G_log_known_basis']=(4*np.abs(X-.5)-1).T@(np.log(y)-np.log(y).mean())/n,time.perf_counter()-st
    return out
def metrics(s,j):
    i,k=np.triu_indices(len(j),1); nz=j[i]!=j[k]; dif=np.sign(s[i]-s[k]); true=np.sign(j[i]-j[k])
    top=len(set(np.argsort(-s,kind='stable')[:5])&set(np.argsort(-j,kind='stable')[:5]))/5
    return float(np.mean((dif[nz]==true[nz])+.5*(dif[nz]==0))),float(top)
if __name__=='__main__':
    data=[]
    for kind in ['G','Ishigami_blocks']:
        for d in [32,128]:
            for n in [512,2048]:
                rows=[]
                for rep in range(5):
                    f,j,active=make(kind,d);X=rng.random((n,d));y=f(X)
                    for method,(s,sec) in scores(X,y,kind,690900+rep).items():
                        acc,top=metrics(s,j); row=dict(kind=kind,d=d,n=n,rep=rep,method=method,acc=acc,top5=top,sec=sec)
                        if active is not None:
                            z=s[active,None]-s[None,j==0]
                            row['interaction_acc']=float(np.mean((z>0)+.5*(z==0)))
                        rows.append(row); data.append(row)
                for method in sorted({a['method'] for a in rows}):
                    z=[a for a in rows if a['method']==method]
                    fields=['acc','top5','sec']+(['interaction_acc'] if kind!='G' else [])
                    print(kind,d,n,method,{k:float(np.mean([a[k] for a in z])) for k in fields},flush=True)
    with open('gor9_results.json','w') as f:json.dump(data,f,indent=2)

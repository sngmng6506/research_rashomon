"""IMP-2: small raw-importance adaptation pilot, known fair-sign input law."""
import itertools,time,json
import numpy as np
from scipy.linalg import cho_factor,cho_solve
from scipy.special import softmax
from sklearn.linear_model import Lasso,Ridge
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
D,N=12,48
S=[s for k in (1,2,3) for s in itertools.combinations(range(D),k)]
INC=np.array([[i in s for i in range(D)] for s in S],float)
ORDER=INC.sum(1).astype(int)
W=np.stack([np.where(ORDER==k,1/(ORDER==k).sum(),0) for k in (1,2,3)])
NOISE=(.25,1.)
SEED=8202

def sample(r,family):
    x=r.choice([-1.,1.],(N,D));f=np.prod(np.where(INC[None,:,:],x[:,None,:],1),axis=-1)
    k=int(r.integers(1,4));noise=float(r.choice(NOISE));b=np.zeros(len(S));ids=np.flatnonzero(ORDER==k)
    if family=='dense':b=r.normal(size=len(S))*np.sqrt(W[k-1])
    elif family=='single':b[r.choice(ids)]=r.normal()
    elif family=='multi':b[r.choice(ids,4,replace=False)]=r.normal(size=4)/2
    elif family=='hub':
        hub=r.integers(D);ids=np.flatnonzero((ORDER>=2)&(INC[:,hub]>0));b[r.choice(ids,5,replace=False)]=r.normal(size=5)/np.sqrt(5);noise=.5
    else:raise ValueError(family)
    y=f@b+r.normal(size=N)*np.sqrt(noise)
    return f,y,b*b@INC

def estimates(f,y):
    # Six dense and six sparse-single components; uniform prior over family/order/noise.
    dense=[];single=[];ld=[];ls=[]
    xy=f.T@y;yy=y@y
    for w in W:
        a=f*w;K=a@f.T
        for noise in NOISE:
            C=K+noise*np.eye(N);fac=cho_factor(C);alpha=cho_solve(fac,y)
            m=a.T@alpha;var=w-(a*cho_solve(fac,a)).sum(0)
            dense.append((m*m+var)@INC);ld.append(-.5*(2*np.log(np.diag(fac[0])).sum()+y@alpha))
            v=noise/(noise+N);m=xy/(noise+N)
            log=-.5*(N*np.log(noise)+np.log1p(N/noise)+yy/noise-xy*xy/(noise*(noise+N)))
            keep=w>0;pr=softmax(log[keep]);single.append((pr*(v+m[keep]**2))@INC[keep]);ls.append(float(np.logaddexp.reduce(log[keep])-np.log(keep.sum())))
    E=np.array(dense+single);l=np.array(ld+ls);post=softmax(l)
    bma=post@E;uniform=E.mean(0);map_=E[np.argmax(l)]
    dense_only=softmax(ld)@np.array(dense)
    sparse_only=softmax(ls)@np.array(single)
    las=[]
    for a in (.05,.15,.3):
        model=Lasso(alpha=a,max_iter=1000,tol=1e-4,fit_intercept=False).fit(f,y)
        las.append(model.coef_**2@INC)
    moments=[]
    for i in range(D):
        z=(xy[INC[:,i]>0]/N)**2;moments.append([z.mean(),z.max(),*np.sort(z)[-3:]])
    feat=np.column_stack([E.T,bma,dense_only,sparse_only,np.stack(las,1),moments,np.broadcast_to(post,(D,len(post))),np.full(D,yy/N)])
    return {'dense':dense_only,'single':sparse_only,'bma':bma,'uniform':uniform,'map':map_,'lasso05':las[0],'lasso15':las[1],'lasso30':las[2]},feat

def metric(s,t):
    i,j=np.triu_indices(D,1);delta=t[i]-t[j];ok=np.abs(delta)>1e-10;z=np.sign(s[i]-s[j]);return [np.mean((s-t)**2),np.mean(abs(s-t)),np.mean((z[ok]==np.sign(delta[ok]))+.5*(z[ok]==0)) if ok.any() else .5]

def main():
    r=np.random.default_rng(SEED);data=[];st=time.perf_counter()
    for group,fs in [('train',['dense','single']*128),('val',['dense','single']*32),('dense',['dense']*64),('single',['single']*64),('multi',['multi']*64),('hub',['hub']*64)]:
        for family in fs:
            f,y,t=sample(r,family);s,z=estimates(f,y);data.append((group,t,s,z))
    print('FEATURE_TIME',time.perf_counter()-st,flush=True)
    tr=[v for v in data if v[0]=='train'];va=[v for v in data if v[0]=='val'];X=np.concatenate([v[3] for v in tr]);Y=np.concatenate([v[1] for v in tr]);VX=np.concatenate([v[3] for v in va]);VY=np.concatenate([v[1] for v in va])
    st=time.perf_counter();models={}
    for name,choices in [('ridge',[Ridge(alpha=a) for a in (.1,1,10,100)]),('mlp',[MLPRegressor(hidden_layer_sizes=(32,),alpha=a,max_iter=100,random_state=SEED) for a in (.001,.01)])]:
        best=np.inf
        for estimator in choices:
            m=make_pipeline(StandardScaler(),estimator).fit(X,Y);risk=np.mean((np.maximum(m.predict(VX),0)-VY)**2)
            if risk<best:models[name]=m;best=risk
        print('VAL',name,best,flush=True)
    print('TRAIN_TIME',time.perf_counter()-st,flush=True)
    for group in ('dense','single','multi','hub'):
        rows=[v for v in data if v[0]==group];scores={}
        for _,t,s,z in rows:
            s=dict(s);s.update({k:np.maximum(m.predict(z),0) for k,m in models.items()});s['prior']=np.full(D,2/D)
            for k,p in s.items():scores.setdefault(k,[]).append(metric(p,t))
        for k,v in scores.items():print('RESULT',group,k,json.dumps(np.mean(v,0).tolist()),flush=True)
        for k in models:
            diff=np.array(scores[k])[:,0]-np.array(scores['bma'])[:,0];b=np.random.default_rng(SEED+1);bt=diff[b.integers(0,len(diff),(5000,len(diff)))].mean(1);print('PAIRED',group,k,json.dumps([diff.mean(),*np.quantile(bt,[.025,.975])]),flush=True)
if __name__=='__main__':main()

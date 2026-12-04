"""TFM-8: isolate normalization loss vs frozen readout on fresh finite-prior tasks.
No architecture expansion. Exact posterior teacher is an oracle diagnostic only.
"""
import argparse,json,time
from pathlib import Path
import numpy as np
import torch
from scipy.special import logsumexp,roots_legendre
import tfm7_posterior as q
import tfm5_frozen_pilot as p
from tfm3_probe import extract

SEED=7808
D,N=q.D,q.N

def direction_bayes(x,y,nq=96,rmax=30):
    f=q.dictionary(x)
    v=f-f.mean(0);u=y-y.mean();u/=np.linalg.norm(u);t=u@v
    nodes,w=roots_legendre(nq);r=(nodes+1)*rmax/2;w=w*rmax/2
    base=(N-2)*np.log(r)-r*r/2+np.log(w)
    a=logsumexp(base[:,None]+r[:,None]*t[None,:],axis=0)
    b=logsumexp(base[:,None]-r[:,None]*t[None,:],axis=0)
    l=q.LOGPRIOR-.5*(v*v).sum(0)+np.logaddexp(a,b)-np.log(2)
    mass=np.exp(l-logsumexp(l))
    return .5*(mass@q.INC)

def task(r):
    # Generate in float64 for oracle, match prior from TFM-7.
    x=r.choice([-1.,1.],(N,D));k=int(r.choice([2,3]));s=r.choice(D,k,replace=False)
    y=r.choice([-1.,1.])*np.prod(x[:,s],1)+r.normal(size=N)
    t=np.zeros(D);t[s]=.5
    return x,y,t

def boot(a):
    rr=np.random.default_rng(SEED+2);b=a[rr.integers(0,len(a),(5000,len(a)))].mean(1)
    return [float(a.mean()),*np.quantile(b,[.025,.975]).tolist()]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--checkpoint',type=Path,required=True);args=ap.parse_args()
    torch.set_num_threads(2);p.SEED=SEED
    # TFM-7 self_test uses float32 dot products; test exact oracle in float64 instead.
    x=np.ones((N,D));y=np.zeros(N)
    a,b,r=q.posterior(x,y)
    np.testing.assert_allclose(a,1.25/D,atol=1e-12,rtol=0)
    np.testing.assert_allclose(b,0,atol=1e-12,rtol=0)
    rr=np.random.default_rng(SEED+3)
    for _ in range(12):
        x,y,t=task(rr);perm=rr.permutation(D)
        a,b,r=q.posterior(x,y);c,e,z=q.posterior(x[:,perm],y)
        np.testing.assert_allclose(c[np.argsort(perm)],a,atol=1e-12,rtol=0)
        np.testing.assert_allclose(e[np.argsort(perm)],b,atol=1e-12,rtol=0)
        assert r>=0
    print('FLOAT64_POSTERIOR_CHECKS PASS',flush=True)
    rng=np.random.default_rng(SEED);X,Y,T=map(np.stack,zip(*(task(rng) for _ in range(448))))
    tr=np.arange(256);va=np.arange(256,320);te=np.arange(320,448)
    B,P,R=map(np.stack,zip(*(q.posterior(x,y) for x,y in zip(X,Y))))
    Z=np.stack([direction_bayes(x,y) for x,y in zip(X,Y)])
    err=max(np.max(np.abs(direction_bayes(X[i],Y[i],192,40)-Z[i])) for i in te)
    assert err<1e-9
    # Sign flips of constant columns change candidate parity sign only, not support mass.
    for i in te[:8]:
        x=X[i].copy();x[:,0]=1
        a=direction_bayes(x,Y[i]);x[:,0]=-1
        np.testing.assert_allclose(a,direction_bayes(x,Y[i]),atol=1e-10)
        np.testing.assert_allclose(a,direction_bayes(x,3*Y[i]+2),atol=1e-10)
    prior=np.full_like(T[te],1.25/D)
    norm_loss=((Z[te]-B[te])**2).mean(1);prior_loss=((prior-B[te])**2).mean(1)
    print('ORACLE',json.dumps({'norm_loss':boot(norm_loss),'prior_excess':float(prior_loss.mean()),'fraction':float(norm_loss.mean()/prior_loss.mean()),'bayes_risk':float(R[te].mean()),'quadrature_delta':err}),flush=True)
    scores={'bayes':B[te],'normalized_bayes':Z[te],'prior':prior,'mean_plugin':P[te]}
    # Output mean/std and original X column mean/std restore the discarded affine stats.
    # In this fair-sign task X sign for constant columns is irrelevant for support score.
    ym=np.broadcast_to(Y.mean(1)[:,None,None],(len(X),D,1))
    ys=np.broadcast_to(Y.std(1)[:,None,None],(len(X),D,1))
    stats=np.concatenate([ym,ys,X.mean(1)[...,None],X.std(1)[...,None]],-1).astype('float32')
    def fit(name,f,target):
        st=time.perf_counter();s,vl,npar=p.train_head(f,target,tr,va)
        scores[name]=s[te]
        print('HEAD',name,json.dumps({'val_mse':vl,'params':npar,'seconds':time.perf_counter()-st}),flush=True)
    def mfeat(x,y):
        f=q.dictionary(x);c=(f.T@y/N)**2
        out=[]
        for i in range(D):
            v=c[q.INC[:,i].astype(bool)];out.append([v.mean(),v.max(),*np.sort(v)[-4:]])
        return out
    mf=np.array([mfeat(x,y) for x,y in zip(X,Y)],dtype='float32')
    fit('stats_teacher',stats,B);fit('moments_teacher',mf,B)
    fit('moments_realized',mf,T)
    for key,model in p.get_models(args.checkpoint).items():
        st=time.perf_counter();cache=[]
        for i in range(0,len(X),8):
            cache.append(extract(model,torch.tensor(X[i:i+8],dtype=torch.float32),torch.tensor(Y[i:i+8],dtype=torch.float32))['row_2'].numpy())
        f=np.concatenate(cache)
        print('EXTRACT',key,(time.perf_counter()-st)/len(X),flush=True)
        fit(key+'_realized',f,T)
        fit(key+'_teacher',f,B)
        fit(key+'_scale_teacher',np.concatenate([f,stats],-1),B)
    for k,s in scores.items():
        v=np.array([q.metrics(a,t,b) for a,t,b in zip(s,T[te],B[te])])
        print('RESULT',k,json.dumps(dict(zip(['mse','mae','pair','bayes_excess_mse','sum_score'],v.mean(0).tolist()))),flush=True)
    for a,b in [('pre_scale_teacher','pre_teacher'),('pre_teacher','pre_realized'),('pre_scale_teacher','random_scale_teacher'),('pre_scale_teacher','moments_teacher'),('pre_scale_teacher','mean_plugin'),('pre_scale_teacher','prior'),('pre_teacher','normalized_bayes')]:
        diff=((scores[a]-B[te])**2-(scores[b]-B[te])**2).mean(1)
        print('PAIRED',a,b,json.dumps(boot(diff)),flush=True)
    print('DONE',flush=True)
if __name__=='__main__':main()

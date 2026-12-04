"""TFM-7 exact finite-prior posterior energy diagnostic (not a broad benchmark).
Uniform fair sign inputs, uniform support among degree 2 or 3 with equal order prior,
fair coefficient sign, known noise variance 1 and population Y variance 2.
"""
import argparse,itertools,json,time
from pathlib import Path
import numpy as np
import torch
from scipy.special import logsumexp
import tfm5_frozen_pilot as p
from tfm3_probe import extract

SEED=7707
D,N=16,16
SUP=[s for k in (2,3) for s in itertools.combinations(range(D),k)]
INC=np.array([[i in s for i in range(D)] for s in SUP],dtype=float)
LOGPRIOR=np.array([np.log(.5/sum(len(t)==len(s) for t in SUP)) for s in SUP])
PAIRS=np.triu_indices(D,1)

def dictionary(x):
    return np.column_stack([np.prod(x[:,s],axis=1) for s in SUP])

def posterior(x,y):
    f=dictionary(x)
    t=f.T@y
    logw=LOGPRIOR[:,None]-np.log(2)+np.stack((t,-t),1)
    w=np.exp(logw-logsumexp(logw))
    mass=w.sum(1);beta=w[:,0]-w[:,1]
    direct=.5*(mass@INC);plug=.5*((beta**2)@INC)
    assert abs(w.sum()-1)<1e-9 and np.all(direct>=plug-1e-9)
    # Conditional squared-score Bayes risk per variable.
    risk=np.mean(.5*direct-direct**2)
    return direct,plug,risk

def sample(rng):
    x=rng.choice([-1.,1.],(N,D));k=int(rng.choice([2,3]));s=rng.choice(D,k,replace=False)
    y=rng.choice([-1.,1.])*np.prod(x[:,s],1)+rng.normal(size=N)
    t=np.zeros(D);t[s]=.5
    return x.astype('float32'),y.astype('float32'),t.astype('float32')

def metrics(s,t,b):
    i,j=PAIRS;valid=t[i]!=t[j];z=np.sign(s[i]-s[j]);r=np.sign(t[i]-t[j])
    return [float(np.mean((s-t)**2)),float(np.mean(np.abs(s-t))),
            float(np.mean((z[valid]==r[valid])+.5*(z[valid]==0))),
            float(np.mean((s-b)**2)),float(s.sum())]

def order_change(a,b):
    i,j=PAIRS
    return np.mean(np.sign(a[...,i]-a[...,j])!=np.sign(b[...,i]-b[...,j]))

def self_test():
    x=np.ones((N,D));y=np.zeros(N)
    a,b,r=posterior(x,y)
    np.testing.assert_allclose(a,1.25/D,atol=1e-12);np.testing.assert_allclose(b,0,atol=1e-12)
    rng=np.random.default_rng(SEED)
    for _ in range(12):
        x,y,t=sample(rng);a,b,r=posterior(x,y);q=rng.permutation(D)
        c,e,z=posterior(x[:,q],y)
        np.testing.assert_allclose(c[np.argsort(q)],a,atol=1e-12)
        np.testing.assert_allclose(e[np.argsort(q)],b,atol=1e-12)
        assert r>=0
    print('EXACT_POSTERIOR_CHECKS PASS',flush=True)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--checkpoint',type=Path,required=True);args=ap.parse_args()
    torch.set_num_threads(2);p.SEED=SEED;self_test()
    rng=np.random.default_rng(SEED)
    X,Y,T=map(np.stack,zip(*(sample(rng) for _ in range(384))))
    tr=np.arange(256);va=np.arange(256,320);te=np.arange(320,384)
    B,P,R=map(np.stack,zip(*(posterior(x.astype(float),y.astype(float)) for x,y in zip(X,Y))))
    scores={'bayes':B[te],'bayes_mean_plugin':P[te],
            'prior':np.full_like(T[te],1.25/D)}
    print('BAYES',json.dumps({'irreducible_mse':float(R[te].mean()),'mean_plugin_excess_conditional_mse':float(((P[te]-B[te])**2).mean()),'mean_directional_gap':float((B[te]-P[te]).mean())}),flush=True)
    # Same prior and sample budget; learned moments of actual candidate pair/triple dictionary.
    # No true support or labels at test time.
    def mfeat(x,y):
        f=dictionary(x);c=(f.T@y/N)**2
        result=[]
        for i in range(D):
            v=c[INC[:,i].astype(bool)]
            result.append([v.mean(),v.max(),*np.sort(v)[-4:]])
        return result
    mf=np.array([mfeat(x,y) for x,y in zip(X,Y)],dtype='float32')
    s,vl,pars=p.train_head(mf,T,tr,va);scores['learned_moments']=s[te]
    print('HEAD learned_moments',vl,pars,flush=True)
    # Original and independent permuted view; four draws per view including its base.
    # Map all output positions back to the original table columns.
    q=np.random.default_rng(SEED+9)
    perms=np.empty((2,4,len(te),D),dtype=int)
    for j in range(len(te)):
        perms[0,0,j]=np.arange(D);perms[1,0,j]=q.permutation(D)
        for v in range(2):
            for k in range(1,4):perms[v,k,j]=perms[v,0,j][q.permutation(D)]
    XP=np.stack([X[i][:,z] for qs in perms.reshape(-1,len(te),D) for i,z in zip(te,qs)])
    YP=np.tile(Y[te],(8,1));XX=np.concatenate([X,XP]);YY=np.concatenate([Y,YP])
    targets=np.concatenate([T,np.zeros((len(XP),D),dtype='float32')])
    for key,model in p.get_models(args.checkpoint).items():
        st=time.perf_counter();cache=[]
        for i in range(0,len(XX),8):
            cache.append(extract(model,torch.from_numpy(XX[i:i+8]),torch.from_numpy(YY[i:i+8]))['row_2'].numpy())
        f=np.concatenate(cache)
        print('EXTRACT',key,(time.perf_counter()-st)/len(XX),flush=True)
        s,vl,pars=p.train_head(f,targets,tr,va)
        print('HEAD',key,vl,pars,flush=True)
        raw=s[len(X):].reshape(2,4,len(te),D)
        aligned=np.take_along_axis(raw,np.argsort(perms,axis=-1),axis=-1)
        np.testing.assert_allclose(aligned[0,0],s[te],rtol=1e-4,atol=1e-5)
        avg=aligned.mean(1)
        scores[key+'_k1']=aligned[0,0];scores[key+'_k4']=avg[0]
        print('PERM',key,json.dumps({'k1_mae':float(np.abs(aligned[0,0]-aligned[1,0]).mean()),'k4_mae':float(np.abs(avg[0]-avg[1]).mean()),'k1_order':float(order_change(aligned[0,0],aligned[1,0])),'k4_order':float(order_change(avg[0],avg[1]))}),flush=True)
    # Public point predictor, no per-task weight updates; same known reference and scale.
    from tabicl import TabICLRegressor
    reg=TabICLRegressor(model_path=args.checkpoint,allow_auto_download=False,device='cpu',n_estimators=1,norm_methods='none',feat_shuffle_method='none',n_jobs=2,use_amp=False,kv_cache=False,random_state=SEED)
    M=32;pred=[];st=time.perf_counter()
    for i in te:
        reg.fit(X[i],Y[i]);r=np.random.default_rng(SEED+int(i))
        a=r.choice([-1.,1.],(M,D)).astype('float32');b=r.choice([-1.,1.],(M,D)).astype('float32')
        copies=[a]
        for j in range(D):
            c=a.copy();c[:,j]=b[:,j];copies.append(c)
        yh=reg.predict(np.concatenate(copies),output_type='mean').reshape(D+1,M)
        pred.append(np.clip(((yh[1:]-yh[0])**2).mean(1)/4,0,1))
    scores['tfm_predict']=np.stack(pred)
    print('PRED_TIME',(time.perf_counter()-st)/len(te),flush=True)
    for k,s in scores.items():
        v=np.array([metrics(a,t,b) for a,t,b in zip(s,T[te],B[te])])
        print('RESULT',k,json.dumps(dict(zip(['mse','mae','pair','bayes_excess_mse','sum_score'],v.mean(0).tolist()))),flush=True)
        if k!='bayes':
            # Conditional MSE gap to exact mean plug, negative favors method.
            diff=((s-B[te])**2-(P[te]-B[te])**2).mean(1)
            r=np.random.default_rng(SEED+12);boot=diff[r.integers(0,len(te),(5000,len(te)))].mean(1)
            print('GAP_VS_PLUGIN',k,json.dumps([float(diff.mean()),*np.quantile(boot,[.025,.975]).tolist()]),flush=True)
    print('DONE',flush=True)
if __name__=='__main__':main()

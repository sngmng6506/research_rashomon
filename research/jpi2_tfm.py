"""JPI-2 small public TabICLv2 fantasy-update diagnostic.
Raw J (not normalized): known Gaussian-linear and finite Walsh priors.
"""
import argparse,json,time
from pathlib import Path
import numpy as np
import torch
from scipy.special import logsumexp,ndtr,ndtri
from scipy.optimize import brentq
from tabicl import TabICLRegressor
import jpi1_oracle as o

SEED=7902
D,N=o.D,o.N
Q=np.arange(.1,1,.2)
K=6
A=o.A
G=o.G
FLIP=o.FLIP

def energy(mu,cov=None):
    # Exact integration over fair-sign inputs; coordinate flip (not resampling).
    diff=mu[:,None]-mu[FLIP]
    s=(diff**2).mean(0)/4
    if cov is not None:
        v=np.diag(cov)
        s+=(v[:,None]+v[FLIP]-2*cov[np.arange(len(A))[:,None],FLIP]).mean(0)/4
    return s

def make_task(rng,family):
    idx=rng.integers(0,len(A),N)
    if family=='linear':
        beta=rng.normal(size=D)/np.sqrt(D)
        y=A[idx]@beta+rng.normal(size=N)
        C=np.linalg.inv(D*np.eye(D)+A[idx].T@A[idx])
        m=C@A[idx].T@y
        mu=A@m;cov=A@C@A.T
        def quant(i):return mu[i]+np.sqrt(1+cov[i,i])*ndtri(Q)
        def post(i,u,j):return mu[j]+cov[j,i]*(u-mu[i])/(1+cov[i,i])
        B=m*m+np.diag(C)
        np.testing.assert_allclose(energy(mu,cov),B,atol=1e-12)
    else:
        k=rng.choice([2,3]);s=tuple(sorted(rng.choice(D,k,replace=False)));h=o.SUP.index(s)
        y=rng.choice([-1,1])*o.F[idx,h]+rng.normal(size=N)
        t=o.F[idx].T@y;l=np.r_[o.LP+t,o.LP-t]-np.log(2);w=np.exp(l-logsumexp(l))
        mu=G@w;cov=(G*w)@G.T-np.outer(mu,mu)
        def quant(i):
            p=w[G[i]>0].sum()
            return np.array([brentq(lambda z:p*ndtr(z-1)+(1-p)*ndtr(z+1)-q,-10,10) for q in Q])
        def post(i,u,j):
            lw=np.log(w)+u*G[i];ww=np.exp(lw-logsumexp(lw));return G[j]@ww
        B=(w[:len(o.SUP)]+w[len(o.SUP):])@o.INC
        np.testing.assert_allclose(energy(mu,cov),B,atol=1e-12)
    return idx,y,mu,cov,B,quant,post

def gp(idx,y):
    # Fixed generic RBF prior, known observation noise variance 1.
    gram=np.exp(-((A[:,None]-A[None,:])**2).sum(-1)/(2*D))
    k=gram[:,idx];C=gram[np.ix_(idx,idx)]+np.eye(N)
    mu=k@np.linalg.solve(C,y);cov=gram-k@np.linalg.solve(C,k.T)
    return energy(mu,cov)

def diagnostic(anchors,pairs,base,labels,updated):
    # Arrays K x Q x (D+1), first query = fresh anchor prediction.
    # Raw unnormalized J_i = .5 E[U(mu_plus(A)-mu_plus(flip_i(A)))].
    v=labels[:,:,None]*updated
    score=.5*(v[:,:,0,None]-v[:,:,1:]).mean((0,1))
    tower=np.mean(np.abs(updated.mean(1)-base))
    asym=[]
    for r,j in enumerate(pairs):
        a,b=2*r,2*r+1
        asym.append(abs(v[a,:,j+1].mean()-v[b,:,j+1].mean()))
    return score,float(tower),float(np.mean(asym))

def metrics(s,b):
    i,j=np.triu_indices(D,1);diff=b[i]-b[j];keep=np.abs(diff)>1e-10;ds=s[i]-s[j]
    return [float(((s-b)**2).mean()),float(np.abs(s-b).mean()),float(np.mean((np.sign(ds[keep])==np.sign(diff[keep]))+.5*(ds[keep]==0))) if keep.any() else .5,float(s.sum()),float((s<0).mean())]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--checkpoint',required=True,type=Path);args=ap.parse_args()
    torch.set_num_threads(2);rng=np.random.default_rng(SEED)
    reg=TabICLRegressor(model_path=args.checkpoint,allow_auto_download=False,device='cpu',n_estimators=1,norm_methods='none',feat_shuffle_method='none',n_jobs=2,use_amp=False,kv_cache=False,random_state=SEED)
    for family in ['linear','walsh']:
        rows=[];times=[]
        for task in range(6):
            idx,y,mu,cov,B,quant,post=make_task(rng,family)
            # Three random anchor pairs chosen independently of y; reciprocity auditable.
            paircols=rng.integers(D,size=K//2);aa=rng.integers(len(A),size=K//2)
            anchors=np.column_stack([aa,FLIP[aa,paircols]]).ravel()
            query=np.column_stack([anchors,FLIP[anchors]])
            label=np.stack([quant(i) for i in anchors])
            upd=np.array([[post(i,u,j) for u in v] for i,v,j in zip(anchors,label,query)])
            oracle,t0,a0=diagnostic(anchors,paircols,mu[query],label,upd)
            st=time.perf_counter()
            reg.fit(A[idx],y);base=reg.predict(A,output_type=['mean','quantiles'],alphas=Q.tolist())
            base_time=time.perf_counter()-st
            pred=np.asarray(base['mean']).reshape(len(A))
            tq=np.asarray(base['quantiles']).reshape(len(A),len(Q))[anchors]
            assert np.isfinite(tq).all()
            st=time.perf_counter();actual=[]
            for i,values,j in zip(anchors,tq,query):
                uout=[]
                for u in values:
                    reg.fit(np.vstack([A[idx],A[i]]),np.r_[y,u])
                    # Anchor query remains a fresh query, not a copied observed label.
                    uout.append(np.asarray(reg.predict(A[j],output_type='mean')).reshape(D+1))
                actual.append(uout)
            elapsed=time.perf_counter()-st
            actual=np.array(actual)
            jpi,t1,a1=diagnostic(anchors,paircols,pred[query],tq,actual)
            scores={'exact_mean_plugin':energy(mu),'exact_matched_update':oracle,
                    'gp_rbf':gp(idx,y),'prior':np.full(D,1/D if family=='linear' else 2.5/D),
                    'tfm_mean_plugin':energy(pred),'tfm_jpi':jpi}
            row={k:metrics(s,B) for k,s in scores.items()}
            row['coherence']=[t0,a0,t1,a1]
            row['base_and_update_time']=[base_time,elapsed]
            rows.append(row)
            print('TASK',family,task,json.dumps(row),flush=True)
        for k in rows[0]:
            print('RESULT',family,k,json.dumps(np.mean([v[k] for v in rows],0).tolist()),flush=True)
    print('DONE',flush=True)
if __name__=='__main__':main()

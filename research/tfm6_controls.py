"""TFM-6: independent small matched-task control pilot; one new seed.
python research/tfm6_controls.py --checkpoint /path/to/official.ckpt
"""
import argparse,json,time,warnings
from pathlib import Path
import numpy as np
import torch
from sklearn.linear_model import Lasso
from sklearn.exceptions import ConvergenceWarning
from tabicl import TabICLRegressor
import tfm5_frozen_pilot as p
from tfm3_probe import extract

SEED=7606
D,N=p.D,p.N
ALPHAS=(.03,.06,.12,.24)
M=64

def sparse(x,y):
    z=(y-y.mean())/max(y.std(),1e-8)
    f=np.stack([np.sqrt(3)*x,np.sqrt(5)*(3*x*x-1)/2,np.sqrt(7)*(5*x**3-3*x)/2,3*(35*x**4-30*x*x+3)/8],-1)
    i,j=np.triu_indices(D,1)
    mat=np.concatenate([f.reshape(N,-1),(f[:,i,:,None]*f[:,j,None,:]).reshape(N,-1)],1)
    scores=[]
    for a in ALPHAS:
        m=Lasso(alpha=a,max_iter=3000,tol=1e-5)
        m.fit(mat,z)
        c=m.coef_
        s=(c[:D*4].reshape(D,4)**2).sum(1)
        e=(c[D*4:].reshape(len(i),16)**2).sum(1)
        np.add.at(s,i,e);np.add.at(s,j,e)
        scores.append(np.clip(s,0,1))
    return np.stack(scores,1)

def classical(x,y):
    a,_,_=p.moments(x,y)
    z=(y-y.mean())/max(y.std(),1e-8)
    u=np.sqrt(3)*(2*np.abs(x)-1)
    tri=((u*z[:,None]).mean(0)**2)
    return a,np.concatenate([a,tri[:,None]],1),tri

def pickfreeze(reg,x,y,rng):
    st=time.perf_counter();reg.fit(x,y);setup=time.perf_counter()-st
    a=rng.uniform(-1,1,(M,D)).astype('float32')
    b=rng.uniform(-1,1,(M,D)).astype('float32')
    queries=[a]
    for i in range(D):
        c=a.copy();c[:,i]=b[:,i];queries.append(c)
    st=time.perf_counter()
    yh=reg.predict(np.concatenate(queries),output_type='mean').reshape(D+1,M)
    predtime=time.perf_counter()-st
    s=((yh[1:]-yh[0])**2).mean(1)/(2*max(float(y.var()),1e-12))
    return np.clip(s,0,1),setup,predtime

def summarize(v):
    a=[float(np.nanmean(v[:,j])) if np.isfinite(v[:,j]).any() else None for j in range(4)]
    a[1]=float(np.sqrt(a[1]))
    return dict(zip(('mae','rmse','pair','interaction'),a))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--checkpoint',required=True,type=Path);args=ap.parse_args()
    torch.set_num_threads(2);p.SEED=SEED;torch.manual_seed(SEED);rng=np.random.default_rng(SEED)
    families=['id']*176+['ishigami']*16+['g']*16
    X,Y,T,I=map(np.stack,zip(*(p.task(rng,f) for f in families)))
    tr=np.arange(128);va=np.arange(128,160);test=np.arange(160,208)
    splits={'id':test[:16],'ishigami':test[16:32],'g':test[32:]}
    feat={};pred={};times={};params={}
    st=time.perf_counter()
    basic,enh,tri=map(np.stack,zip(*(classical(x,y) for x,y in zip(X,Y))))
    times['moments_plus_triangle']=(time.perf_counter()-st)/len(X)
    st=time.perf_counter();sparse_scores=np.stack([sparse(x,y) for x,y in zip(X,Y)])
    times['sparse_all_4']=(time.perf_counter()-st)/len(X)
    alpha_idx=int(np.argmin(((sparse_scores[va]-T[va,:,None])**2).mean((0,1))))
    print('SPARSE_ALPHA',ALPHAS[alpha_idx],flush=True)
    pred['sparse']=sparse_scores[:,:,alpha_idx];pred['triangle']=np.clip(tri,0,1)
    pred['prior_mean']=np.full_like(T,T[tr].mean())
    feat['moments']=basic;feat['learned_shrinkage']=np.concatenate([enh,sparse_scores],-1)
    models=p.get_models(args.checkpoint)
    # Evaluate independently permuted test tables using the same fitted readout.
    rr=np.random.default_rng(SEED+9);perms=np.stack([rr.permutation(D) for _ in test])
    XP=np.stack([X[i][:,q] for i,q in zip(test,perms)])
    for key,model in models.items():
        st=time.perf_counter();cache=[]
        for i in range(0,len(X),4):
            cache.append(extract(model,torch.from_numpy(X[i:i+4]),torch.from_numpy(Y[i:i+4]))['row_2'].numpy())
        times[key+'_batched_extract']=(time.perf_counter()-st)/len(X)
        v=np.concatenate(cache)
        st=time.perf_counter()
        for i in test[:8]:
            extract(model,torch.from_numpy(X[i:i+1]),torch.from_numpy(Y[i:i+1]))
        times[key+'_single_extract']=(time.perf_counter()-st)/8
        perm=[]
        for i in range(0,len(test),4):
            perm.append(extract(model,torch.from_numpy(XP[i:i+4]),torch.from_numpy(Y[test[i:i+4]]))['row_2'].numpy())
        feat[key]=np.concatenate([v,np.concatenate(perm)],0)
        print('EXTRACT',key,times[key+'_batched_extract'],flush=True)
    for k,f in feat.items():
        targets=T if len(f)==len(T) else np.concatenate([T,np.zeros_like(T[test])],0)
        st=time.perf_counter();out,vl,npar=p.train_head(f,targets,tr,va);params[k]=npar
        times[k+'_head_train']=time.perf_counter()-st
        pred[k]=out[:len(T)]
        if len(out)>len(T):
            aligned=np.stack([v[np.argsort(q)] for v,q in zip(out[len(T):],perms)])
            print('PERM',k,json.dumps({'mean_abs_score_change':float(np.abs(aligned-out[test]).mean()),'mean_pair_order_change':float(np.mean([1-metrics_perm(a,b) for a,b in zip(aligned,out[test])]))}),flush=True)
        print('HEAD',k,vl,npar,flush=True)
    # Predict once per task on all base + perturbed inputs, one ensemble, no caching.
    reg=TabICLRegressor(model_path=args.checkpoint,allow_auto_download=False,device='cpu',n_estimators=1,norm_methods='none',feat_shuffle_method='none',n_jobs=2,use_amp=False,kv_cache=False,random_state=SEED)
    pred['tfm_predict']=np.zeros_like(T);fit_t=[];pred_t=[]
    for i in test:
        a,ft,pt=pickfreeze(reg,X[i],Y[i],np.random.default_rng(SEED+1000+int(i)))
        pred['tfm_predict'][i]=a;fit_t.append(ft);pred_t.append(pt)
        if (i+1)%16==0:print('PRED_PROGRESS',int(i),flush=True)
    times['predict_fit']=float(np.mean(fit_t));times['predict_queries']=float(np.mean(pred_t))
    for family,idx in splits.items():
        vals={}
        for k,s in pred.items():
            vals[k]=np.array([p.metrics(s[i],T[i],I[i]) for i in idx])
            print('RESULT',family,k,json.dumps(summarize(vals[k])),flush=True)
        for k in ('tfm_predict','sparse','learned_shrinkage','moments','random','triangle'):
            diff=vals['pre'][:,2]-vals[k][:,2];r=np.random.default_rng(SEED+4)
            boot=diff[r.integers(0,len(idx),(5000,len(idx)))].mean(1)
            print('PAIRED',family,k,json.dumps([float(diff.mean()),*np.quantile(boot,[.025,.975]).tolist()]),flush=True)
    print('DONE',json.dumps({'seconds':times,'head_params':params,'predict_query_rows':(D+1)*M}),flush=True)

def metrics_perm(a,b):
    i,j=np.triu_indices(D,1)
    return np.mean(np.sign(a[i]-a[j])==np.sign(b[i]-b[j]))

if __name__=='__main__':main()

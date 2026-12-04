"""TFM-5: fixed small frozen readout pilot; no per-task model fitting.
python research/tfm5_frozen_pilot.py --checkpoint /path/to/official.ckpt
Train 128 tasks, validation 32, fresh ID 32, held-out Ishigami/G 32 each.
All tasks d=16,n=128; source-aligned manual normalization from tfm3_probe.
"""
import argparse, hashlib, json, time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from tfm3_probe import extract

D,N=16,128
SEED=7505
def task(rng,family):
    x=rng.uniform(-1,1,(N,D))
    p=rng.permutation(D)
    j=np.zeros(D); inter=np.zeros(D,dtype=bool)
    if family=='id':
        # Mixture of pure orthonormal atoms; unique supports, no oracle passed.
        phi=np.stack([np.sqrt(3)*x,np.sqrt(5)*(3*x*x-1)/2,np.sqrt(7)*(5*x**3-3*x)/2],-1)
        kind=int(rng.integers(4))
        n_atoms=int(rng.integers(3,9))
        seen=set(); m=np.zeros(N); v=0.
        for _ in range(n_atoms):
            order=1 if kind<2 else int(rng.integers(1,kind+1))
            for tries in range(100):
                ids=tuple(sorted(rng.choice(D,order,replace=False)))
                ks=tuple(int(k) for k in rng.integers(0,1 if kind==0 else 3,order))
                key=(ids,ks)
                if key not in seen:break
            else:continue
            seen.add(key); a=rng.normal();m+=a*np.prod(phi[:,ids,ks],axis=1);j[list(ids)]+=a*a;v+=a*a
            if order>1:inter[list(ids)]=True
        main={ids[0] for ids,ks in seen if len(ids)==1}
        inter[list(main)]=False
    elif family=='ishigami':
        ids=p[:9].reshape(3,3);w=rng.uniform(.3,1.2,3)
        z=np.pi*x[:,ids]; a=7.;b=.1
        m=(np.sin(z[:,:,0])+a*np.sin(z[:,:,1])**2+b*z[:,:,2]**4*np.sin(z[:,:,0]))@w
        a1=.5*(1+b*np.pi**4/5)**2;a2=a*a/8; a13=.5*b*b*np.pi**8*(1/9-1/25)
        j[ids.ravel()]=(w[:,None]**2*np.array([a1+a13,a2,a13])).ravel();v=(w*w).sum()*(a1+a2+a13);inter[ids[:,2]]=True
    elif family=='g':
        q=rng.uniform(.02,.25,D);q*=min(1,2/q.sum())
        m=np.prod(1+np.sqrt(3*q)*(2*np.abs(x)-1),axis=1)
        v=np.prod(1+q)-1;j=q*np.prod(1+q)/(1+q)
    else:raise ValueError(family)
    noise=v*rng.uniform(0,.3)
    y=m+rng.normal(0,np.sqrt(noise),N)
    t=j/(v+noise)
    assert np.isfinite(t).all() and np.all((t>=0)&(t<=1+1e-10))
    return x.astype('float32'),y.astype('float32'),t.astype('float32'),inter

def moments(x,y):
    # Known uniform design available equally; fixed degree-4 pure basis, all pair moments.
    z=(y-y.mean())/max(y.std(),1e-8)
    f=np.stack([np.sqrt(3)*x,np.sqrt(5)*(3*x*x-1)/2,np.sqrt(7)*(5*x**3-3*x)/2,3*(35*x**4-30*x*x+3)/8],-1)
    a=(f*z[:,None,None]).mean(0)
    b=(f*(z*z-1)[:,None,None]).mean(0)
    flat=f.reshape(N,D*4);mat=((flat.T*z)@flat/N).reshape(D,4,D,4).transpose(0,2,1,3)
    e=(mat**2).sum((2,3));np.fill_diagonal(e,0)
    ef=np.sort(e,axis=1)
    out=np.concatenate([a*a,b*b,ef[:,-4:],e.sum(1)[:,None],np.mean(e,axis=1)[:,None]],axis=1)
    direct=np.clip((a*a).sum(1)+e.sum(1),0,1)
    # noise-corrected moment energy control via independent sample halves, no threshold tuning
    def half(lo,hi):
        f0=flat[lo:hi];z0=z[lo:hi]
        a0=f0.T@z0/len(z0);b0=(f0.T*z0)@f0/len(z0)
        return a0,b0
    # Shared sample normalization makes this an approximate split-moment control, not unbiased.
    a0,b0=half(0,N//2);a1,b1=half(N//2,N)
    ee=(b0*b1).reshape(D,4,D,4).sum((1,3));np.fill_diagonal(ee,0)
    split=np.clip((a0*a1).reshape(D,4).sum(1)+ee.sum(1),0,1)
    return out.astype('float32'),direct.astype('float32'),split.astype('float32')

def get_models(path):
    from tabicl._model.tabicl import TabICL
    ck=torch.load(path,map_location='cpu',weights_only=True)
    pre=TabICL(**ck['config']);pre.load_state_dict(ck['state_dict'],strict=True)
    torch.manual_seed(SEED+1)
    cfg=dict(ck['config']);cfg['zero_init']=False
    rand=TabICL(**cfg)
    return {k:m.eval().requires_grad_(False) for k,m in [('pre',pre),('random',rand)]}

def train_head(f,y,tr,va):
    # Shared fixed 32-hidden sigmoid head; per-input dimension differs.
    torch.manual_seed(SEED+2)
    f=torch.tensor(f,dtype=torch.float32);y=torch.tensor(y,dtype=torch.float32)
    mean=f[tr].mean((0,1));sd=f[tr].std((0,1),unbiased=False).clamp_min(1e-5)
    f=((f-mean)/sd).clamp(-10,10)
    model=nn.Sequential(nn.Linear(f.shape[-1],32),nn.GELU(),nn.Linear(32,1),nn.Sigmoid())
    opt=torch.optim.AdamW(model.parameters(),lr=.003,weight_decay=.01)
    gen=torch.Generator().manual_seed(SEED+3);best=float('inf');state=None
    for epoch in range(100):
        model.train()
        for ix in tr[torch.randperm(len(tr),generator=gen).numpy()].reshape(-1,16):
            opt.zero_grad();loss=(model(f[ix]).squeeze(-1)-y[ix]).square().mean();loss.backward();opt.step()
        model.eval()
        with torch.no_grad():vl=(model(f[va]).squeeze(-1)-y[va]).square().mean().item()
        if vl<best:
            best=vl;state={k:v.detach().clone() for k,v in model.state_dict().items()}
    model.load_state_dict(state);model.eval()
    with torch.no_grad():pred=model(f).squeeze(-1).numpy()
    return pred,best,sum(p.numel() for p in model.parameters())

def metrics(s,t,inter):
    i,j=np.triu_indices(D,1);diff=t[i]-t[j];keep=np.abs(diff)>1e-7;sg=np.sign(s[i]-s[j])
    pair=np.mean((sg[keep]==np.sign(diff[keep]))+.5*(sg[keep]==0)) if keep.any() else np.nan
    z=s[inter,None]-s[None,t==0]
    ia=np.mean((z>0)+.5*(z==0)) if z.size else np.nan
    return [np.mean(np.abs(s-t)),np.mean((s-t)**2),pair,ia]
def main():
    p=argparse.ArgumentParser();p.add_argument('--checkpoint',required=True,type=Path);args=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED);rng=np.random.default_rng(SEED)
    families=['id']*192+['ishigami']*32+['g']*32
    data=[task(rng,f) for f in families];X,Y,T,I=map(np.stack,zip(*data))
    tr=np.arange(128);va=np.arange(128,160);splits={'id':np.arange(160,192),'ishigami':np.arange(192,224),'g':np.arange(224,256)}
    feat={};pred={};times={};params={}
    st=time.perf_counter();m=[moments(x,y) for x,y in zip(X,Y)];feat['moments'],pred['dense'],pred['split_dense']=map(np.stack,zip(*m));times['moments']=(time.perf_counter()-st)/len(X)
    models=get_models(args.checkpoint)
    print('CHECKPOINT',hashlib.file_digest(args.checkpoint.open('rb'),'sha256').hexdigest(),flush=True)
    for key,model in models.items():
        st=time.perf_counter(); cache={}
        for i in range(0,len(X),4):
            out=extract(model,torch.from_numpy(X[i:i+4]),torch.from_numpy(Y[i:i+4]))
            for k,v in out.items():cache.setdefault(k,[]).append(v.numpy())
        for k,v in cache.items():feat[key+'_'+k]=np.concatenate(v)
        times[key]=(time.perf_counter()-st)/len(X)
        print('EXTRACT',key,times[key],{k:tuple(feat[key+'_'+k].shape) for k in cache},flush=True)
    for k,f in feat.items():
        st=time.perf_counter();pred[k],vl,np_=train_head(f,T,tr,va);params[k]=np_;print('HEAD',k,'val_mse',vl,'params',np_,'train_seconds',time.perf_counter()-st,flush=True)
    for family,idx in splits.items():
        vals={}
        for k,s in pred.items():
            v=np.array([metrics(s[i],T[i],I[i]) for i in idx]);vals[k]=v
            result=[float(np.nanmean(v[:,j])) if np.isfinite(v[:,j]).any() else None for j in range(4)]
            result[1]=float(np.sqrt(result[1]))
            print('RESULT',family,k,json.dumps(dict(zip(['mae','rmse','pair','interaction'],result))),flush=True)
        for k in ('moments','random_row_2','split_dense','dense'):
            diff=vals['pre_row_2'][:,2]-vals[k][:,2];rr=np.random.default_rng(SEED+4);boot=diff[rr.integers(0,len(idx),(5000,len(idx)))].mean(1)
            print('PAIRED',family,k,json.dumps([float(diff.mean()),*np.quantile(boot,[.025,.975]).tolist()]),flush=True)
    print('DONE',json.dumps({'extraction_seconds_per_task':times,'head_params':params}),flush=True)
if __name__=='__main__':main()

"""DOFL-19 diagnostic: no real-data or independent task validation."""
import json, time, math
import numpy as np
import torch
from torch import nn
from scipy.stats import beta

torch.set_num_threads(1)
D=64; N=4096; NV=16384; Q=24; STEPS=300; B=256; H=16; SEED=1919
rng=np.random.default_rng(SEED)
def draw(n):
    x=rng.choice([-1.,1.],(n,D)).astype('float32')
    y=.45*x[:,0]+.25*x[:,1]+.20*x[:,2]*x[:,3]+.10*x[:,4]*x[:,5]
    return torch.from_numpy(x),torch.from_numpy(y)
x,y=draw(N); xv,yv=draw(NV)
J=np.zeros(D); J[:6]=np.array([.45,.25,.20,.20,.10,.10])**2
I,Jj=np.triu_indices(D,1); nonzero=J[I]!=J[Jj]
class Model(nn.Module):
    def __init__(self):
        super().__init__(); self.id=nn.Embedding(D,8); self.token=nn.Sequential(nn.Linear(9,H),nn.Tanh(),nn.Linear(H,H)); self.head=nn.Sequential(nn.Linear(H+16,32),nn.Tanh(),nn.Linear(32,4),nn.Tanh()); self.score=nn.Parameter(torch.zeros(D))
    def forward(self,x,p):
        ids=self.id(torch.arange(D)); tok=self.token(torch.cat([ids[None].expand(x.shape[0],-1,-1),x[:,:,None]],-1)); a,b=p.T
        context=(tok.sum(1)[:,None]-tok[:,a]-tok[:,b])/math.sqrt(D)
        return self.head(torch.cat([context,ids[a][None].expand(len(x),-1,-1),ids[b][None].expand(len(x),-1,-1)],-1))
def quantities(x,y,p,g):
    a,b=p.T; xi=x[:,a]; xj=x[:,b]; c=2*(xi<0).long()+(xj<0).long(); mask=nn.functional.one_hot(c,4).to(g.dtype)
    ga=g[:,:,0]-g[:,:,3]; gb=g[:,:,1]-g[:,:,2]; u=2*y[:,None]*(xi+xj); v=2*y[:,None]*(xi-xj)
    t=(ga*v+u*gb-ga*gb)/4
    q=(y[:,None,None]-g)**2; counts=mask.sum(0); ms=(q*mask).sum(0)/counts.clamp_min(1)
    rad=(torch.sqrt(ms[:,0]+1e-8)+torch.sqrt(ms[:,3]+1e-8))*(torch.sqrt(ms[:,1]+1e-8)+torch.sqrt(ms[:,2]+1e-8))/4
    return t,rad,mask,q,counts

def train(mode):
    torch.manual_seed(SEED); model=Model(); opt=torch.optim.Adam(model.parameters(),lr=.003); start=time.perf_counter(); losses=[]
    for step in range(STEPS):
        idx=torch.randint(N,(B,)); a=torch.randint(D,(Q,)); b=torch.randint(D-1,(Q,)); b=b+(b>=a); p=torch.stack([torch.minimum(a,b),torch.maximum(a,b)],1)
        g=model(x[idx],p); t,r,mask,q,cnt=quantities(x[idx],y[idx],p,g); valid=(cnt>0).all(1); direction=(model.score[p[:,0]]-model.score[p[:,1]]).clamp(-1,1)
        if not valid.any(): continue
        if mode=='ordinal': loss=(.02+r-direction*t.mean(0)).relu()[valid].mean()
        else: loss=(q*mask).sum()/mask.sum()+(.02+r.detach()-direction*t.mean(0).detach()).relu()[valid].mean()
        opt.zero_grad(); loss.backward(); opt.step(); losses.append(float(loss.detach()))
    return model, time.perf_counter()-start, [float(np.mean(losses[:20])),float(np.mean(losses[-20:]))]

def eb(z,range_,delta,mask=None):
    if mask is None:
        n=z.shape[0]; mu=z.mean(0); var=z.var(0,unbiased=True)
    else:
        n=mask.sum(0); mu=(z*mask).sum(0)/n.clamp_min(1); var=((z-mu)**2*mask).sum(0)/(n-1).clamp_min(1)
    t=math.log(2/delta); e=(2*var*t/torch.as_tensor(n).clamp_min(1)).sqrt()+7*range_*t/(3*(torch.as_tensor(n)-1).clamp_min(1)); return mu,e,torch.as_tensor(n)>=2

def cert(p,head,alpha):
    # fixed known |Y|<=1, |g_c|<=1. center range 6, squared residual range 4.
    outs=[]
    for z in p.split(8):
        # chunk rows for bounded memory
        g=torch.cat([head(w,z) for w in xv.split(512)],0)
        t,_,mask,q,cnt=quantities(xv,yv,z,g); tbar,et,_=eb(t,6,alpha/6)
        mu,eq,valid=eb(q,4,alpha/6,mask); r=(mu+eq).clamp(0,4).sqrt(); rho=(r[:,0]+r[:,3])*(r[:,1]+r[:,2])/4
        lower=tbar-rho-et; upper=tbar+rho+et
        lower[~valid.all(1)]=-torch.inf; upper[~valid.all(1)]=torch.inf
        outs.append(torch.stack([lower,upper],1))
    return torch.cat(outs).numpy()

def evaluate(name,score,head,seconds,extra):
    s=score.detach().numpy(); leader=int(np.argmax(s)); p=torch.tensor([[leader,j] for j in range(D) if j!=leader]); start=time.perf_counter(); ints=cert(p,head,.05/(D-1)); elapsed=time.perf_counter()-start
    # approximate audit: random strict pair proposal, includes true ties as errors
    ar=np.random.default_rng(1920); ia=ar.integers(D,size=72); ja=ar.integers(D-1,size=72); ja+=ja>=ia; ap=np.stack([np.where(s[ia]>=s[ja],ia,ja),np.where(s[ia]>=s[ja],ja,ia)],1); audit=cert(torch.tensor(ap),head,.025/72); k=int((audit[:,0]<=0).sum()); upper=1 if k==72 else float(beta.ppf(.975,k+1,72-k));
    return dict(method=name,leader=leader,non_tied_pair_accuracy=float(np.mean(np.sign(s[I]-s[Jj])[nonzero]==np.sign(J[I]-J[Jj])[nonzero])),top1_correct_edges=int(((ints[:,0]>0)&(J[leader]>J[p[:,1].numpy()])).sum()),top1_wrong_edges=int(((ints[:,0]>0)&(J[leader]<=J[p[:,1].numpy()])).sum()),top1_full=bool((ints[:,0]>0).all()),strict_audit_fail=k,strict_audit_upper=upper,train_seconds=seconds,top1_cert_seconds=elapsed,**extra)

with torch.no_grad():
    start=time.perf_counter(); marginal=(x.T@y/N)**2; cell_mean=torch.stack([y[(2*(x[:,i]<0).long()+(x[:,j]<0).long())==c].mean() for i,j in zip(I,Jj) for c in range(4)]).reshape(-1,4); table=torch.zeros(D,D,4); table[I,Jj]=cell_mean; table[Jj,I]=cell_mean[:,[0,2,1,3]]
    def const(w,p): return table[p[:,0],p[:,1]][None].expand(len(w),-1,-1)
    out=[evaluate('marginal+constant',marginal,const,time.perf_counter()-start,{})]
    start=time.perf_counter(); # orthogonal degree-two coefficients; hard threshold using known bound and union bound
    c=(x.T@y/N); a=(x.T@(x*y[:,None])/N); thr=math.sqrt(2*math.log(2*(D+len(I))/.05)/N); c=c*(c.abs()>thr); a=a*(a.abs()>thr); a.fill_diagonal_(0); intercept=y.mean(); score=c.square()+a.square().sum(1)
    def poly(w,p):
        # yhat(w) minus terms involving i,j, then insert cell-specific values
        i,j=p.T; wa=w@a; base=intercept+w@c+.5*(wa*w).sum(1); ri=c[i]+wa[:,i]-a[i,j]*w[:,j]; rj=c[j]+wa[:,j]-a[i,j]*w[:,i]; common=base[:,None]-ri*w[:,i]-rj*w[:,j]-a[i,j]*w[:,i]*w[:,j]; signs=torch.tensor([[1,1],[1,-1],[-1,1],[-1,-1]],dtype=w.dtype); return (common[:,:,None]+ri[:,:,None]*signs[:,0]+rj[:,:,None]*signs[:,1]+a[i,j][None,:,None]*(signs[:,0]*signs[:,1])).clamp(-1,1)
    out.append(evaluate('degree2_fourier',score,poly,time.perf_counter()-start,{'threshold':thr,'nonzero_coeffs':int((c!=0).sum()+(a!=0).sum()/2)}))
for mode in ['ordinal','mse']:
    model,secs,loss=train(mode)
    with torch.no_grad():
        p=torch.tensor([[0,1],[2,3]]); w=x[:32].clone(); g=model(w,p); # exclude pair independently
        errs=[]
        for k,(i,j) in enumerate(p):
            z=w.clone(); z[:,i]*=-1;z[:,j]*=-1;errs.append(float((model(z,p)[:,k]-g[:,k]).abs().max()))
        assert max(errs)<2e-6
        out.append(evaluate('shared_'+mode,model.score,model,secs,{'loss_first_last':loss,'params':sum(p.numel() for p in model.parameters()),'exclusion_max_error':max(errs)}))
print(json.dumps({'torch':torch.__version__,'numpy':np.__version__,'d':D,'ntrain':N,'nval':NV,'steps':STEPS,'pairs_per_step':Q,'truth_strict_tie_fraction':float(1-nonzero.mean()),'results':out},indent=2))

import json
from pathlib import Path
import numpy as np
from scipy.linalg import solve
from rc5_oracle import oracle_radius

def walsh(y):
    a=np.asarray(y,dtype=float).copy(); n=len(a); h=1
    while h<n:
        b=a.reshape(-1,2*h); u=b[:,:h].copy(); v=b[:,h:].copy(); b[:,:h]=u+v; b[:,h:]=u-v; h*=2
    return a/n

def kernel(x,z,kind):
    s=x@z.T/x.shape[1]
    return np.exp(2*(s-1)) if kind=='rbf' else (1+s)**3/8

def fit_predict(x,y,grid,kind):
    K=kernel(x,x,kind); K.flat[::len(x)+1]+=0.01
    a=solve(K,y,assume_a='pos'); return kernel(grid,x,kind)@a

def run():
    rng=np.random.default_rng(1919); rows=[]
    for p in (10,12):
        ids=np.arange(1<<p); bits=(ids[:,None]>>np.arange(p))&1; grid=(1-2*bits).astype(float); deg=bits.sum(1); w=1/np.arange(1,p)**2
        pairs=[(0,1),(0,2),(1,2)]; keys=pairs+[(j,i) for i,j in pairs]
        def energy(c,i,j,local=False):
            sel=(bits[:,j]==0)&(bits[:,i]==(0 if local else 1)); k=deg+int(local)
            return np.bincount(k[sel],weights=c[sel]**2,minlength=p+1)[1:p]
        for act in ('relu','tanh'):
            for rep in range(3):
                A=rng.normal(size=(p,48))/np.sqrt(p); b=rng.normal(size=48)*.4; v=rng.normal(size=48)/np.sqrt(48)
                h=grid@A+b; y=(np.maximum(h,0) if act=='relu' else np.tanh(h))@v; y=(y-y.mean())/y.std(); c=walsh(y)
                truth={k:energy(c,*k) for k in keys}
                for B in (256,1024):
                    ig=rng.choice(len(grid),B,replace=False); il=ig[:B//4]; estimates={}
                    for kind in ('rbf','poly3'):
                        cg=walsh(fit_predict(grid[ig],y[ig],grid,kind)); estimates['global_'+kind]={k:energy(cg,*k) for k in keys}
                        cs={}
                        for i in range(3):
                            keep=np.arange(p)!=i; target=grid[il,i]*(y[il]-y[il^(1<<i)])/2
                            # local function excludes coordinate i; full-grid prediction for exact Walsh analysis
                            cs[i]=walsh(fit_predict(grid[il][:,keep],target,grid[:,keep],kind))
                        estimates['shared_'+kind]={k:energy(cs[k[0]],*k,local=True) for k in keys}
                    for name,est in estimates.items():
                        for i,j in pairs:
                            a,b=truth[i,j],truth[j,i]; ah,bh=est[i,j],est[j,i]; d=w@(a-b); dh=w@(ah-bh)
                            # both oriented radii, independently of true ranking
                            r=np.array([oracle_radius(np.sqrt(a),np.sqrt(b),w),oracle_radius(np.sqrt(b),np.sqrt(a),w)])
                            rh=np.array([oracle_radius(np.sqrt(ah),np.sqrt(bh),w),oracle_radius(np.sqrt(bh),np.sqrt(ah),w)])
                            rows.append(dict(p=p,activation=act,rep=rep,budget=B,method=name,pair=[i,j],contrast_error=float(abs(d-dh)),radius_error=float(np.mean(abs(r-rh))),rank_correct=bool(d*dh>0),true_radius=r.tolist(),estimated_radius=rh.tolist(),decision_correct=float(np.mean((r>.002)==(rh>.002))),tail_energy=float(np.sum(c[deg>3]**2))))
    return rows
if __name__=='__main__':
    rows=run(); Path(__file__).with_name('rc19_results.json').write_text(json.dumps(rows,indent=2));
    for B in (256,1024):
        for m in sorted(set(r['method'] for r in rows)):
            a=[r for r in rows if r['budget']==B and r['method']==m];print(B,m,len(a),*[round(float(np.mean([r[k] for r in a])),7) for k in ('contrast_error','radius_error','rank_correct','decision_correct')])
    print('tail energy mean',np.mean([r['tail_energy'] for r in rows]))

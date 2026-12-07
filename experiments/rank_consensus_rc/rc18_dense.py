import numpy as np, json
from itertools import combinations
from scipy.linalg import solve
from rc5_oracle import oracle_radius
from pathlib import Path
rng=np.random.default_rng(1818)
w=1/np.arange(1,4)**2

def design(x,sets):
 return np.concatenate([np.prod(x[:,s],axis=2) for s in sets if len(s)],axis=1).astype(float)
def ridge(A,y):
 n,d=A.shape; lam=1e-3
 if n<d: return A.T@solve(A@A.T+lam*np.eye(n),y,assume_a='pos')
 return solve(A.T@A+lam*np.eye(d),A.T@y,assume_a='pos')
def run():
 rows=[]
 for p in (20,30):
  sets=[np.array(list(combinations(range(p),k))) for k in (1,2,3)]; ss=[tuple(s) for a in sets for s in a]; idx={s:i for i,s in enumerate(ss)}; deg=np.array([len(s) for s in ss]); pairs=list(combinations(range(3),2)); localsets={i:[np.array(list(combinations([j for j in range(p) if j!=i],k))).reshape(-1,k) for k in (1,2)] for i in range(3)}
  masks={(i,j):np.array([i in s and j not in s for s in ss]) for i,j in [(i,j) for i,j in pairs]+[(j,i) for i,j in pairs]}
  def energies(c,i,j): return np.array([np.sum(c[masks[i,j]&(deg==k)]**2) for k in (1,2,3)])
  for mode in ('dense','factorized'):
   for rep in range(4):
    if mode=='dense': beta=rng.normal(size=len(ss))
    else:
     u=rng.normal(size=p); beta=np.array([np.prod(u[list(s)]) for s in ss])
    for k in (1,2,3): beta[deg==k]*=np.sqrt([.2,.3,.5][k-1])/np.linalg.norm(beta[deg==k])
    def f(x): return design(x,sets)@beta
    def sample(n): return rng.choice([-1,1],size=(n,p))
    for B in (512,2048):
     x=sample(B); g=ridge(design(x,sets),f(x)); estimates={'global_ridge':{(i,j):energies(g,i,j) for i,j in masks}}
     # shared local: baseline and three single-coordinate flips, exact budget
     x=sample(B//4); y=f(x); loc={}
     for i in range(3):
      xf=x.copy(); xf[:,i]*=-1; d=x[:,i]*(y-f(xf))/2; A=np.column_stack([np.ones(len(x)),design(x,localsets[i])]); c=ridge(A,d); loc[i]={():c[0]}; loc[i].update({tuple(s):v for s,v in zip([s for a in localsets[i] for s in a],c[1:])})
     estimates['shared_ridge']={(i,j):np.array([sum(v*v for s,v in loc[i].items() if len(s)==k-1 and j not in s) for k in (1,2,3)]) for i,j in masks}
     # 8 queries per pair parity observation; allocate equally
     direct={}; n=B//(8*len(pairs))
     for i,j in pairs:
      x=sample(n); vals=[]
      for base in (x,-x):
       ys=[]
       for a,b in ((1,1),(-1,1),(1,-1),(-1,-1)):
        xx=base.copy(); xx[:,i]=a;xx[:,j]=b;ys.append(f(xx))
       pp,mp,pm,mm=ys;vals.append(((pp-mp+pm-mm)/4,(pp+mp-pm-mm)/4))
      for l,key in enumerate(((i,j),(j,i))):
       odd=(vals[0][l]-vals[1][l])/2;even=(vals[0][l]+vals[1][l])/2; var=even.var(ddof=1);direct[key]=np.array([max(0,even.mean()**2-var/n),np.mean(odd**2),var])
     estimates['parity_direct']=direct
     for name,est in estimates.items():
      for i,j in pairs:
       a,b=energies(beta,i,j),energies(beta,j,i); ah,bh=est[i,j],est[j,i]; delta=w@(a-b); dh=w@(ah-bh); r=oracle_radius(np.sqrt(a),np.sqrt(b),w);rh=oracle_radius(np.sqrt(ah),np.sqrt(bh),w)
       rows.append(dict(p=p,mode=mode,rep=rep,budget=B,method=name,pair=[i,j],contrast_error=float(abs(delta-dh)),radius_error=abs(r-rh),rank_correct=bool(delta*dh>0),true_radius=r,estimated_radius=rh,decision_correct=bool((r>.002)==(rh>.002))))
 return rows
if __name__=='__main__':
 rows=run();Path(__file__).with_name('rc18_results.json').write_text(json.dumps(rows,indent=2));
 for mode in ('dense','factorized'):
  for B in (512,2048):
   for m in ('global_ridge','shared_ridge','parity_direct'):
    a=[r for r in rows if r['mode']==mode and r['budget']==B and r['method']==m];print(mode,B,m,len(a),*[round(float(np.mean([r[k] for r in a])),7) for k in ('contrast_error','radius_error','rank_correct','decision_correct')],flush=True)

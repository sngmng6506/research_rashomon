import numpy as np
from itertools import combinations
from scipy.optimize import brentq

def oracle_radius(a,b,w):
    # distance squared to weighted quadratic contrast <= 0
    if np.dot(w,a*a-b*b)<=0: return 0.
    tmax=1/max(w)
    def g(t): return np.dot(w,(a/(1+t*w))**2-(b/(1-t*w))**2)
    t=np.nextafter(tmax,0.)
    if g(t)<0:
        t=brentq(g,0,t,xtol=1e-14)
        h1=-t*w*a/(1+t*w); h2=t*w*b/(1-t*w)
        return float(h1@h1+h2@h2)
    # hard case: absent negative component in top eigenspace
    top=w==max(w); a1=a/(1+tmax*w); b1=np.zeros_like(b)
    b1[~top]=b[~top]/(1-tmax*w[~top]); extra=max(0,np.dot(w,a1*a1-b1*b1)/max(w))
    return float(np.sum((a1-a)**2)+np.sum((b1-b)**2)+extra)

def generate(p,q,rng,mode):
    subsets=[s for k in range(1,q+1) for s in combinations(range(p),k)]
    k=np.array([len(s) for s in subsets]); v=rng.normal(size=len(k))**2
    if mode=='additive': v[k>1]=0
    elif mode=='sparse': v*=rng.random(len(k))<.1
    elif mode=='high': v*=k**4
    elif mode=='mixed': v*=np.exp(rng.normal(size=q))[k-1]
    if not v.sum(): v[0]=1
    v/=v.sum(); M=np.array([[i in s for s in subsets] for i in range(p)],dtype=bool)
    J=M@(v/k**2); A=np.stack([M@(v*(k==j)) for j in range(1,q+1)],axis=1)
    B=np.stack([(M*(v*(k==j)))@M.T for j in range(1,q+1)],axis=2)
    return J,A,B,v,M,k

def run():
    rng=np.random.default_rng(42); errors=[]; counts=0; hard=oracle_radius(np.array([1.]),np.array([0.]),np.array([1.])); assert abs(hard-.5)<1e-12
    for p in [4,8,12]:
      for mode in ['additive','sparse','dense','high','mixed']:
       for _ in range(8):
        J,A,B,v,M,k=generate(p,min(3,p-1),rng,mode); w=1/np.arange(1,A.shape[1]+1)**2
        for i,j in combinations(range(p),2):
         if J[i]<J[j]: i,j=j,i
         a=np.sqrt(np.maximum(A[i]-B[i,j],0)); b=np.sqrt(np.maximum(A[j]-B[i,j],0)); r=oracle_radius(a,b,w)
         aa=np.sqrt(np.array([v[(M[i]&~M[j])&(k==z)].sum() for z in range(1,len(w)+1)])); bb=np.sqrt(np.array([v[(M[j]&~M[i])&(k==z)].sum() for z in range(1,len(w)+1)])); rr=oracle_radius(aa,bb,w)
         errors.append(abs(r-rr)); counts+=1
    print('tasks=120 pairs=',counts,'max summary vs direct energy error=',max(errors),'hard case=',hard)
if __name__=='__main__': run()

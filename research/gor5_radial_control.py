"""GOR-5 exploratory radial Gaussian ranking comparison.
Run OPENBLAS_NUM_THREADS=1 python research/gor5_radial_control.py
Known r=2, radial structure, standard Gaussian design and |Y|<=1.
Compare full-label diagonal certificate, spectral point estimate, split-label shared probe certificate.
"""
import numpy as np
from scipy.special import ndtr
from scipy.stats import kendalltau

rng=np.random.default_rng(6505)
T=8.; delta=.05
A=np.sqrt(T+1)
bias=2*(A*np.exp(-A*A/2)/np.sqrt(2*np.pi)+(1-A*A)*ndtr(-A))

def est(z,y,dim):
    v=np.clip(z,-T,T)*y.reshape((-1,)+(1,)*(z.ndim-1))
    n=len(y); t=np.log(4*dim/delta)
    return v.mean(0),bias+np.sqrt(2*v.var(0,ddof=1)*t/n)+7*(2*T)*t/(3*(n-1))

def spectral(X,y,r):
    M=(X.T*y)@X/len(y)-y.mean()*np.eye(X.shape[1])
    ev,U=np.linalg.eigh(M); ix=np.argsort(abs(ev))[-r:]
    return U[:,ix],np.sign(ev[ix[-1]])

def cnt(lo,hi,true):
    cert=lo[:,None]>hi[None,:]
    return cert.sum(),(cert&(true[:,None]<=true[None,:])).sum()

if __name__=='__main__':
    for d in [32,128,256]:
        for n in [4096,32768]:
            out=[]
            for rep in range(8):
                w=rng.normal(size=(d,2)); w[:8]*=4
                B=np.linalg.qr(w)[0]; true=np.sum(B**2,axis=1)
                X=rng.normal(size=(n,d)); z=X@B
                y=np.where(np.sum(z*z,axis=1)>2,1.,-1.)*np.where(rng.random(n)<.1,-1.,1.)
                mu,h=est(X**2-1,y,d)
                direct=cnt(np.maximum(0,abs(mu)-h),abs(mu)+h,true)
                U,_=spectral(X,y,2); spec=np.sum(U**2,axis=1)
                W,s=spectral(X[:n//2],y[:n//2],2)
                Z=X[n//2:]; Y=s*y[n//2:]; P=Z@W
                a,ha=est(Z[:,:,None]*P[:,None,:]-W,Y,2*d+4)
                C,hc=est(P[:,:,None]*P[:,None,:]-np.eye(2),Y,2*d+4)
                C=(C+C.T)/2; eta=np.linalg.norm(hc,'fro'); lam,V=np.linalg.eigh(C)
                ok=lam.min()>eta; er=np.linalg.norm(ha,axis=1)
                if ok:
                    zz=a@V
                    l=np.maximum(0,np.sqrt(np.sum(zz**2/(lam+eta),axis=1))-er/np.sqrt(lam.min()+eta))**2
                    u=(np.sqrt(np.sum(zz**2/(lam-eta),axis=1))+er/np.sqrt(lam.min()-eta))**2
                    shared=cnt(l,u,true); score=np.sum(zz**2/lam,axis=1)
                    tau=kendalltau(true,score).statistic
                else:
                    shared=(0,0); tau=np.nan
                out.append([kendalltau(true,abs(mu)).statistic,kendalltau(true,spec).statistic,tau,*direct,*shared,ok])
            arr=np.array(out)
            print(d,n,'mean',np.nanmean(arr,axis=0),'counts',arr[:,3:7].sum(0),flush=True)

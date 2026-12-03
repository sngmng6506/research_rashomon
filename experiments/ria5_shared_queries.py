import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
import time
import numpy as np
from sklearn.datasets import load_breast_cancer, load_digits, load_diabetes
from sklearn.model_selection import train_test_split
from threadpoolctl import threadpool_limits

# Ridge with training-only centering; intercept unpenalized.
def prepare(X,y):
    mu=X.mean(0); sd=X.std(0); sd[sd==0]=1
    return (X-mu)/sd,y-y.mean(),mu,sd,y.mean()

def direct(X,y,Z,alpha):
    p=X.shape[1]; out=[]
    for j in range(p):
        keep=np.arange(p)!=j
        A=X[:,keep]; B=Z[:,keep]
        b=np.linalg.solve(A.T@A+alpha*np.eye(p-1), A.T@y)
        out.append(B@b)
    return np.column_stack(out)

def cached_refits(X,y,Z,alpha):
    p=X.shape[1]; G=X.T@X+alpha*np.eye(p); g=X.T@y; out=[]
    for j in range(p):
        keep=np.arange(p)!=j
        b=np.linalg.solve(G[np.ix_(keep,keep)],g[keep])
        out.append(Z[:,keep]@b)
    return np.column_stack(out)

def shared(X,y,Z,alpha):
    p=X.shape[1]; G=X.T@X+alpha*np.eye(p)
    H=np.linalg.solve(G,np.eye(p)); beta=H@(X.T@y)
    return (Z@beta)[:,None]-(Z@H)*(beta/np.diag(H))[None,:]

def shared_risk(X,y,Z,t,alpha):
    p=X.shape[1]; H=np.linalg.solve(X.T@X+alpha*np.eye(p),np.eye(p)); beta=H@(X.T@y)
    k=beta/np.diag(H); r=t-Z@beta
    # No need to materialize n_eval x p prediction/loss table; paired differences
    # are determined by these p risks, though paired uncertainty needs row-level data.
    a=H@(Z.T@r)/len(t); b=np.sum(H*(Z.T@Z@H),axis=0)/len(t)
    return np.mean(r*r)+2*k*a+k*k*b

def median_ms(f,reps=21):
    f(); times=[]
    for _ in range(reps):
        s=time.perf_counter_ns(); f(); times.append((time.perf_counter_ns()-s)/1e6)
    return float(np.median(times))

def main():
    rng=np.random.default_rng(61205); checks=0
    for p in (2,3,8,20):
        for n in (p-1,p,4*p):
            for alpha in (.01,1,20):
                X=rng.normal(size=(n,p)); X[:,-1]=X[:,0]  # collinearity
                y=rng.normal(size=n); Z=rng.normal(size=(19,p)); t=rng.normal(size=19)
                P=direct(X,y,Z,alpha); Q=shared(X,y,Z,alpha)
                assert np.allclose(P,Q,atol=1e-9,rtol=1e-8); checks+=1
                assert np.allclose(np.mean((t[:,None]-P)**2,axis=0),shared_risk(X,y,Z,t,alpha),atol=1e-9,rtol=1e-8);checks+=1
    print('checks',checks)
    D=load_digits(); Xd=np.delete(D.data,27,axis=1); yd=D.data[:,27]
    sets=[('diabetes',*load_diabetes(return_X_y=True,scaled=False)),('breast_cancer',*load_breast_cancer(return_X_y=True)),('digits_pixel27',Xd,yd)]
    for name,X,y in sets:
        A,Z,u,t=train_test_split(X,y,test_size=.3,random_state=61205)
        A,u,mu,sd,ym=prepare(A,u); Z=(Z-mu)/sd;t=t-ym; alpha=10.
        f=lambda:direct(A,u,Z,alpha)
        g=lambda:shared(A,u,Z,alpha)
        h=lambda:shared_risk(A,u,Z,t,alpha)
        P,Q=f(),g(); rr=np.mean((t[:,None]-P)**2,axis=0); sr=h()
        assert np.allclose(P,Q,atol=1e-9,rtol=1e-8)
        assert np.allclose(rr,sr,atol=1e-9,rtol=1e-8)
        assert np.allclose(P,cached_refits(A,u,Z,alpha),atol=1e-9,rtol=1e-8)
        # Compare strict directions only when above numerical tolerance.
        diff=rr[:,None]-rr[None,:]; stable=abs(diff)>1e-9
        assert np.all(np.sign(diff[stable])==np.sign((sr[:,None]-sr[None,:])[stable]))
        x,w,y,z=median_ms(f),median_ms(lambda:cached_refits(A,u,Z,alpha)),median_ms(g),median_ms(h)
        print(name, 'train/test/p',len(A),len(Z),A.shape[1], 'max_pred_err',float(np.max(abs(P-Q))), 'max_risk_err',float(np.max(abs(rr-sr))), 'ms direct/cached/shared/risk',x,w,y,z,'speedup direct/cached',x/z,w/z, 'stable_pairs',int(stable.sum()/2))

if __name__=='__main__':
    with threadpool_limits(limits=1): main()

"""Joint top-k feasibility on empirical OLS ellipsoid, Gaussian reference."""
import itertools as it,time,json
import numpy as np
from scipy.linalg import cholesky,solve_triangular
from scipy.optimize import nnls
from sklearn.datasets import load_diabetes,load_linnerud

def solve(a,H,eps,k):
    d=len(a); V=np.linalg.inv(H); r=np.sqrt(eps*np.diag(V)); lo=np.maximum(abs(a)-r,0);hi=abs(a)+r
    # Exact weak pair comparison via distance to either equality hyperplane.
    cons=np.zeros((d,d),bool)
    for i,j in it.permutations(range(d),2):
        rad=min((a[i]-s*a[j])**2/(V[i,i]+V[j,j]-2*s*V[i,j]) for s in [-1,1])
        cons[i,j]=abs(a[i])>abs(a[j]) and rad>eps
    combos=list(it.combinations(range(d),k));marg=[];pair=[];joint=[];gap=[];checks=0;unknown=[]
    signopts=[(1,-1) if abs(a[i])<=r[i] else (int(np.sign(a[i])),) for i in range(d)]
    signs=np.array(list(it.product(*signopts))); L=cholesky(H,lower=True); Linv=solve_triangular(L,np.eye(d),lower=True)
    for T in combos:
        B=tuple(i for i in range(d) if i not in T)
        if any(lo[j]>hi[i] for i in T for j in B):continue
        marg.append(T)
        if any(cons[j,i] for i in T for j in B):continue
        pair.append(T)
        A=np.vstack([np.eye(d),np.array([np.eye(d)[i]-np.eye(d)[j] for i in T for j in B])])
        bestlo=np.inf;besthi=np.inf
        for s in signs:
            G=A*s; M=G@Linv.T; v=-L.T@a
            lam,_=nnls(M.T,v,maxiter=2000)
            u=M.T@lam; z=a+Linv.T@u; x=s*z
            # dual lower bound, and a strictly feasible repaired magnitude vector
            lower=2*lam@(-G@a)-u@u
            x=np.maximum(x,0); cutoff=max(x[list(B)],default=0.)
            x[list(T)]=np.maximum(x[list(T)],cutoff+1e-7)
            z=s*x;delta=z-a;upper=delta@H@delta
            bestlo=min(bestlo,lower);besthi=min(besthi,upper);checks+=1
            if besthi<eps-1e-7:break
        if besthi<eps-1e-7:joint.append(T)
        elif bestlo>eps+1e-7:gap.append((T,float(bestlo)))
        else:unknown.append(T)
    return marg,pair,joint,gap,unknown,checks,len(signs)

def run(name,X,y,k):
    X=X-X.mean(0);y=y-y.mean();C=X.T@X/len(X);beta=np.linalg.solve(C,X.T@y/len(X));risk=np.mean((y-X@beta)**2)
    # Gaussian reference with same design covariance, not empirical conditional distribution.
    w=1/np.sqrt(np.diag(np.linalg.inv(C)));a=beta*w;H=C/w[:,None]/w[None,:]
    rng=np.random.default_rng(9303);d=len(a);v=rng.normal(size=(20000,d));v/=np.linalg.norm(v,axis=1)[:,None];v*=rng.random(len(v))[:,None]**(1/d);L=cholesky(H,lower=True);u=solve_triangular(L.T,v.T,lower=False).T
    for rel in (.01,.05,.1):
        eps=rel*risk;st=time.perf_counter();m,p,j,g,un,c,s=solve(a,H,eps,k);dt=time.perf_counter()-st
        top=np.sort(np.argsort(-np.abs(a+np.sqrt(eps)*u),axis=1)[:,:k],axis=1);seen=[set(map(tuple,top[:n])) for n in (100,1000,20000)]
        assert not (seen[-1]-set(j)-set(un)),(name,rel,seen[-1]-set(j)-set(un))
        print(json.dumps(dict(dataset=name,n=len(X),d=d,k=k,rel=rel,risk=risk,eps=eps,marginal=len(m),pair=len(p),joint=len(j),unknown=len(un),sample=[len(x) for x in seen],solves=c,signs=s,seconds=dt,example=g[0] if g else None,missing=sorted(set(j)-seen[-1])[:3])),flush=True)
if __name__=='__main__':
    X,y=load_diabetes(return_X_y=True);run('diabetes',X,y,3)
    X,Y=load_linnerud(return_X_y=True);run('linnerud_weight',X,Y[:,0],1)

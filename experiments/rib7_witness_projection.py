import json,itertools
import numpy as np
from scipy.optimize import minimize,nnls
from sklearn.datasets import load_diabetes
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

def cost(A,beta,B):
    C=A@B; b=-A@beta
    if np.all(b<=1e-10): return 0.,0.
    x0=np.linalg.lstsq(B,-beta,rcond=None)[0]
    z=minimize(lambda u:.5*u@u,x0,jac=lambda u:u,constraints=[dict(type='ineq',fun=lambda u:C@u-b,jac=lambda u:C)],method='SLSQP',options={'ftol':1e-11,'maxiter':300})
    u=z.x
    if np.min(C@u-b)<-1e-6: raise RuntimeError(z.message)
    active=np.abs(C@u-b)<1e-5; lam=np.zeros(len(b))
    if active.any():lam[active]=nnls(C[active].T,u,maxiter=1000)[0]
    lower=2*b@lam-np.linalg.norm(C.T@lam)**2; upper=u@u
    if upper-lower>1e-5:raise RuntimeError(('gap',upper-lower))
    return max(0.,lower),upper
def top_claim(d,subset):
    E=np.eye(d);out=[]
    for signs in itertools.product([-1,1],repeat=len(subset)):
        a=[]
        for i,s in zip(subset,signs):
            a.append(s*E[i])
            for j in range(d):
                if j not in subset:a.extend([s*E[i]-E[j],s*E[i]+E[j]])
        out.append(np.array(a))
    return out
def union_cost(claim,beta,B):
    x=[cost(A,beta,B) for A in claim];return min(v[0] for v in x),min(v[1] for v in x)
def witness(A,b,R):
    C=A@R; t=-A@b; x0=np.linalg.solve(R,-b)
    z=minimize(lambda u:.5*u@u,x0,jac=lambda u:u,constraints=[dict(type='ineq',fun=lambda u:C@u-t,jac=lambda u:C)],method='SLSQP',options={'ftol':1e-11,'maxiter':300})
    assert min(C@z.x-t)>=-1e-6
    return z.x
def basis(anchor,candidates,k):
    vs=[anchor/np.linalg.norm(anchor)]
    for v in candidates.T:
        v=v-np.array(vs).T@(np.array(vs)@v)
        if np.linalg.norm(v)>1e-9:vs.append(v/np.linalg.norm(v))
        if len(vs)==k:break
    return np.array(vs).T
def run(seed):
    X,y=load_diabetes(return_X_y=True); X,V,y,w=train_test_split(X,y,test_size=.35,random_state=seed); sc=StandardScaler().fit(X);X=sc.transform(X);V=sc.transform(V); mu=y.mean(); sd=y.std();y=(y-mu)/sd;w=(w-mu)/sd
    d=X.shape[1]; H=X.T@X/len(X);e,U=np.linalg.eigh(H);R=(U/np.sqrt(e))@U.T;root=(U*np.sqrt(e))@U.T;b=np.linalg.lstsq(X,y,rcond=None)[0];anchor=root@b; mse=np.mean((X@b-y)**2);rng=np.random.default_rng(seed+700);claims=[top_claim(d,s) for s in itertools.combinations(range(d),2)];order=rng.permutation(len(claims));fit=order[:22];ev=order[22:]; W=[]
    for i in fit:
        z=min([witness(A,b,R) for A in claims[i]],key=lambda x:x@x)
        if 1e-10<z@z<=.05*mse:W.append(z/np.linalg.norm(z))
    P=np.eye(d)-np.outer(anchor,anchor)/(anchor@anchor); C=np.array(W).reshape(-1,d)@P;_,_,VT=np.linalg.svd(C,full_matrices=True)
    bv=np.linalg.lstsq(V,w,rcond=None)[0]; mv=np.mean((V@bv-w)**2); full=np.array([union_cost(claims[i],bv,np.linalg.inv(np.linalg.cholesky(V.T@V/len(V))).T)[1] for i in ev]); eligible=full<=.05*mv
    rows=[]
    for k in (5,8):
        for name,candidates in [('pca',U[:,::-1]),('random',rng.normal(size=(d,d))),('witness',VT.T)]:
            Q=basis(anchor,candidates,k);B=R@Q;F=V@B;c=np.linalg.lstsq(F,w,rcond=None)[0];offset=np.mean((F@c-w)**2)-mv; L=np.linalg.cholesky(F.T@F/len(V)); Bv=B@np.linalg.inv(L).T; beta=B@c
            scores=np.array([union_cost(claims[i],beta,Bv)[1]+offset for i in ev]);got=scores<=.05*mv;assert not np.any(got&~eligible)
            rows.append(dict(k=k,method=name,retained=int(got.sum()),eligible=int(eligible.sum()),offset=float(offset),witnesses=len(W)))
    return dict(seed=seed,rows=rows)
if __name__=='__main__':print(json.dumps([run(s) for s in (101,102,103)],indent=2))

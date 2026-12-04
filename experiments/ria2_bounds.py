import numpy as np
from scipy.optimize import linprog


def lp(c, A, z, e, B):
    n = len(c)
    G = np.vstack([np.ones(n), A, -A])
    b = np.r_[B, z+e, -z+e]
    res = linprog(-c, A_ub=G, b_ub=b, bounds=(0,None), method='highs')
    assert res.success, res.message
    return -res.fun


def dual(c, A, z, e, B):
    k,n = A.shape
    G = np.column_stack([-A.T,A.T,-np.ones(n)])
    res = linprog(np.r_[z+e,-z+e,B], A_ub=G,b_ub=-c,
                  bounds=(0,None), method='highs')
    assert res.success, res.message
    return res.fun


def diameter(c,A,e,B):
    n=len(c)
    G=np.vstack([np.r_[np.ones(n),np.zeros(n)],np.r_[np.zeros(n),np.ones(n)],
                 np.column_stack([A,-A]),np.column_stack([-A,A])])
    res=linprog(np.r_[-c,c], A_ub=G,b_ub=np.r_[B,B,2*e,2*e],bounds=(0,None),method='highs')
    assert res.success, res.message
    return -res.fun,res.x[:n],res.x[n:]


def diameter_dual(c,A,e,B):
    k,n=A.shape
    G=np.vstack([np.column_stack([-A.T,A.T,-np.ones(n),np.zeros(n)]),
                 np.column_stack([A.T,-A.T,np.zeros(n),-np.ones(n)])])
    res=linprog(np.r_[2*e,2*e,B,B], A_ub=G,b_ub=np.r_[-c,c],bounds=(0,None),method='highs')
    assert res.success,res.message
    return res.fun


def main():
    rng=np.random.default_rng(61203)
    checks=0
    for p in (3,4,5):
        n=2**p-1
        supports=np.arange(1,n+1)
        c=((supports&1)>0).astype(float)-((supports&2)>0).astype(float)
        for k in (1,3,5,8):
            for _ in range(10):
                B=2.0
                A=rng.integers(0,2,(k,n)).astype(float)
                v=rng.dirichlet(np.ones(n+1))[:-1]*B
                e=rng.choice([0.,.01,.1,.5],k)
                z=A@v+rng.uniform(-1,1,k)*e
                lo=-lp(-c,A,z,e,B); hi=lp(c,A,z,e,B)
                D,v1,v2=diameter(c,A,e,B)
                assert np.isclose(hi,dual(c,A,z,e,B),atol=1e-8);checks+=1
                assert np.isclose(lo,-dual(-c,A,z,e,B),atol=1e-8);checks+=1
                assert lo-1e-8<=c@v<=hi+1e-8;checks+=1
                assert hi-lo<=D+1e-8;checks+=1
                assert np.isclose(D,diameter_dual(c,A,e,B),atol=1e-8);checks+=1
                zz=A@(v1+v2)/2
                assert np.isclose(lp(c,A,zz,e,B)+lp(-c,A,zz,e,B),D,atol=1e-8);checks+=1
    c=np.array([1.,-1.,0.]); A=np.array([[1.,0.,1.],[0.,1.,1.]])
    z=np.array([.7,.6]); e=np.array([.01,.01])
    intervals=[]
    for idx in ([0],[1],[0,1]):
        a=A[idx]; b=z[idx]; err=e[idx]
        intervals.append((-lp(-c,a,b,err,1),lp(c,a,b,err,1)))
    assert np.allclose(intervals,[[-.31,.71],[-.61,.41],[.08,.12]]);checks+=1
    assert np.isclose(diameter(c,A,e,1)[0],.04);checks+=1
    print('120 generated LP cases; checks=',checks,'example intervals=',intervals)

if __name__=='__main__':main()

import numpy as np

def loco(beta, sigma):
    return beta**2 / np.diag(np.linalg.inv(sigma))

def quadratic_loco(beta, A, sigma):
    # m(x)=beta'x+x'Ax, zero mean Gaussian X, symmetric A
    v=1/np.diag(np.linalg.inv(sigma)); d=len(beta); out=[]
    for i in range(d):
        direction=sigma[:,i]*0; direction[i]=1
        # X = W + e_i eta; W_i=E[X_i|X_-i], eta independent W
        W=sigma-v[i]*np.outer(direction,direction)
        out.append(v[i]*(beta[i]**2+4*A[i]@W@A[i])+2*v[i]**2*A[i,i]**2)
    return np.array(out)

def main():
    rng=np.random.default_rng(1818); errors=[]
    for _ in range(12):
        d=5; G=rng.normal(size=(d,d)); S=G@G.T+np.eye(d); b=rng.normal(size=d); A=rng.normal(size=(d,d)); A=(A+A.T)/2
        assert np.allclose(quadratic_loco(b,np.zeros_like(A),S),loco(b,S))
        p=rng.permutation(d); assert np.allclose(quadratic_loco(b[p],A[np.ix_(p,p)],S[np.ix_(p,p)]),quadratic_loco(b,A,S)[p])
        x=rng.multivariate_normal(np.zeros(d),S,size=40000); truth=quadratic_loco(b,A,S)
        for i in range(d):
            keep=np.arange(d)!=i; w=x.copy(); w[:,i]=x[:,keep]@np.linalg.solve(S[np.ix_(keep,keep)],S[keep,i]); v=1/np.linalg.inv(S)[i,i]
            f=lambda z:z@b+np.einsum('ni,ij,nj->n',z,A,z)
            residual=f(x)-f(w)-A[i,i]*v; est=np.mean(residual**2); errors.append(abs(est/truth[i]-1))
    print('linear/permutation checks: 24 passed; MC comparisons:',len(errors),'median relative error:',np.median(errors),'max:',max(errors))
if __name__=='__main__':main()

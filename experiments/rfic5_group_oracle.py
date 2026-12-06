import numpy as np

def reduced(rng,n,D,k,l,A,B,r):
    g=rng.normal(size=(n,2))
    h=np.column_stack([rng.chisquare(t,size=n) if t else np.zeros(n) for t in [k-1,l-1,D-k-l+2]])
    s=np.sqrt((g*g).sum(1)+h.sum(1))
    return A*A-B*B+2*r*(A*g[:,0]-B*g[:,1])/s+r*r*(g[:,0]**2+h[:,0]-g[:,1]**2-h[:,1])/s**2

def full(rng,n,D,k,l,A,B,r):
    z=rng.normal(size=(n,D+2)); x=r*z[:,:D]/np.linalg.norm(z,axis=1)[:,None]
    x[:,0]+=A; x[:,k]+=B
    return (x[:,:k]**2).sum(1)-(x[:,k:k+l]**2).sum(1)

if __name__=='__main__':
    rng=np.random.default_rng(20261207); n=100000
    for D,k,l,A,B in [(8,2,2,.3,.1),(64,16,16,.3,.1),(256,64,64,.3,.1),(16,1,5,.3,.1),(64,16,16,.2,.2),(8,2,2,2,0)]:
        # Match the executed vectorized RNG path for positive degrees.
        if min(k,l)>1:
            g=rng.normal(size=(n,2))
            h=rng.chisquare(np.array([k-1,l-1,D-k-l+2]),size=(n,3))
            s=np.sqrt((g*g).sum(1)+h.sum(1))
            v=A*A-B*B+2*(A*g[:,0]-B*g[:,1])/s+(g[:,0]**2+h[:,0]-g[:,1]**2-h[:,1])/s**2
        else:
            v=reduced(rng,n,D,k,l,A,B,1)
        p=np.mean(v>0); q=np.mean(full(rng,n,D,k,l,A,B,1)>0)
        print(D,k,l,A,B,p,q,abs(p-q))

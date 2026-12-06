"""Exact Rashomon finite-class query counterexample; no learned model."""
import itertools
import numpy as np

def pool(m,a=.25,b=.5,c=1.):
    s=np.array(list(itertools.product([-1.,1.],repeat=m+1)))
    return np.column_stack((c+a*s[:,0],c-a*s[:,0],b*s[:,1:]))

def run(m):
    f=pool(m); ranks=np.sign(f[:,0]**2-f[:,1]**2)
    x0=np.r_[1.,1.,np.zeros(m)]
    assert np.all(f@x0==2.)
    for epsilon in (0.,.49,.5,1.,2.):
        # Population reference is iid centered unit-variance input; truth belongs to pool.
        for t in (0,len(f)//2,len(f)-1):
            r=np.sum((f-f[t])**2,axis=1)<=epsilon
            assert (len(np.unique(ranks[r]))==1)==(epsilon<.5)
    # Uniform finite committee, noiseless axis label queries. All nuisance queries
    # leave both explanation ranks equally plausible until x1 or x2 is queried.
    results=[]
    for t in (0,len(f)//2,len(f)-1):
        keep=np.ones(len(f),bool); q=0
        while len(np.unique(ranks[keep]))>1:
            j=int(np.argmax(f[keep].var(0)))
            keep &= f[:,j]==f[t,j];q+=1
            assert q<=m+1
        assert q==m+1
        keep=f[:,0]==f[t,0]
        assert len(np.unique(ranks[keep]))==1
        results.append(q)
    return len(f),max(results),1

if __name__=='__main__':
    for m in (1,2,4,8,10):
        print(m,*run(m))
    print('PASS')

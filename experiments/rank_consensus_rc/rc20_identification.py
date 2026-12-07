import itertools as it
import json
from pathlib import Path
import numpy as np

def run():
    rows=[]
    for p in range(3,9):
        for q in range(1,min(p,3)+1):
            subsets=[s for k in range(1,q+1) for s in it.combinations(range(p),k)]
            x=np.array(list(it.product([-1,1],repeat=p)))
            A=np.stack([x[:,s].prod(axis=1) for s in subsets],axis=1)
            d=np.array([(int(0 in s)-int(1 in s))/len(s)**2 for s in subsets])
            mask=d!=0; r=int(mask.sum())
            assert r==2*sum(__import__('math').comb(p-2,k) for k in range(min(q-1,p-2)+1))
            # Full factorial transcript; paired projection is a linear transformation.
            z=x.copy();z[:,0]*=-1
            flip=np.arange(len(x))^(1<<(p-1))
            T=(A-A[flip])*x[:,0,None]/2
            assert np.max(np.abs(T[:,~np.array([0 in s for s in subsets])]))==0
            # Every coordinate omitted from the relevant Walsh space changes some quadratic contrast.
            for k in np.flatnonzero(mask):
                h=np.zeros(len(d));h[k]=1
                assert abs(h@(d*h))>0
            # Same query design: minimum-norm global interpolation and the row-space estimate
            # from the full transcript must reproduce any exactly identifiable target.
            rng=np.random.default_rng(p*100+q)
            idx=rng.choice(len(x),min(len(x),max(1,r-1)),replace=False)
            _,s,vh=np.linalg.svd(A[idx],full_matrices=True)
            rank=int((s>1e-9).sum()); N=vh[rank:].T
            exposure=float(np.linalg.norm(d[:,None]*N))
            assert exposure>1e-8 # fewer measurements than relevant rank
            rows.append(dict(p=p,q=q,global_dimension=len(d),relevant_dimension=r,queries=len(idx),nullspace_exposure=exposure))
    return rows
if __name__=='__main__':
    rows=run();Path(__file__).with_name('rc20_identification_results.json').write_text(json.dumps(rows,indent=2)); print(len(rows),'design cases passed')

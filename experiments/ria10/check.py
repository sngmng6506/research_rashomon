import itertools as it,json,sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge
from threadpoolctl import threadpool_limits

root=Path(sys.argv[1]); rows=json.loads((root/'results.json').read_text()); pk=json.loads((root/'packets.json').read_text()); ref=json.loads((root/'reference.json').read_text()); checks=0
with threadpool_limits(limits=1):
    rng=np.random.default_rng(61211)
    for p,n in it.product((3,5,10),(8,32)):
        x=rng.normal(size=(n,p));z=rng.normal(size=(19,p));y=rng.normal(size=n);pairs=np.array(list(it.combinations(range(p),2)));B=np.column_stack([x,x[:,pairs[:,0]]*x[:,pairs[:,1]]]);D=np.column_stack([z,z[:,pairs[:,0]]*z[:,pairs[:,1]]]);mu=B.mean(0);Bc=B-mu;Dc=D-mu;H=np.linalg.solve(Bc.T@Bc+np.eye(B.shape[1]),np.eye(B.shape[1]));be=H@Bc.T@(y-y.mean())
        for j in range(p):
            g=np.r_[j,p+np.flatnonzero((pairs==j).any(1))];keep=np.ones(B.shape[1],bool);keep[g]=False;c=be-H[:,g]@np.linalg.solve(H[np.ix_(g,g)],be[g]);pred=y.mean()+Dc@c
            assert np.allclose(pred,Ridge(alpha=1).fit(B[:,keep],y).predict(D[:,keep]),atol=1e-8);checks+=1
    for p in (3,4,5,6):
        X=np.array(list(it.product((-1.,1.),repeat=p)));b=rng.normal(size=p);pairs=np.array(list(it.combinations(range(p),2)));a=rng.normal(size=len(pairs));m=X@b+(X[:,pairs[:,0]]*X[:,pairs[:,1]])@a;J=b*b
        for k,v in zip(pairs,a):J[k]+=v*v
        for j in range(p):
            # Uniform sign cube: flip j and average the two conditional values.
            Z=X.copy();Z[:,j]*=-1;mp=Z@b+(Z[:,pairs[:,0]]*Z[:,pairs[:,1]])@a
            assert np.isclose(np.mean(((m-mp)/2)**2),J[j]);checks+=1
for key,p in pk.items():
    a=p['arms'];assert a['C']=={k:v for k,v in a['D'].items() if k!='semantics'}=={k:v for k,v in a['E'].items() if k!='semantics'};checks+=1
    assert set(a['A']['initial'])==set(ref[key]);checks+=1
    assert all(a['D']['semantics']['descriptions'][k]!=a['E']['semantics']['descriptions'][k] for k in ref[key]);checks+=1
    for l in range(2,6):
        for d in ('2','4','8'):
            prev=p['levels'][str(l-1)][d];now=p['levels'][str(l)][d];assert all(now[k]==v for k,v in prev.items());checks+=1
print('checks',checks)
for family in ('additive','interaction','gaussian'):
    a=[r for r in rows if r['family']==family];print(family,'init',sum(r['initial_errors'] for r in a),'net8', [sum(r['result'][f'L{l}_8'][1] for r in a) for l in (2,3,4,5)])
for l in (2,3,4,5):
    print('L',l,'mean normalized net', [round(np.mean([r['result'][f'L{l}_{d}'][1]/(r['p']*(r['p']-1)/2) for r in rows]),6) for d in (2,4,8)])

import itertools, math, json
import numpy as np

def partitions(seq):
    if not seq:
        yield []; return
    x,*rest=seq
    for p in partitions(rest):
        yield [[x]]+[b[:] for b in p]
        for i in range(len(p)):
            q=[b[:] for b in p]; q[i].append(x); yield q

x=np.array(list(itertools.product([-1.,1.],repeat=3)))
W=np.array([np.prod(x[:,[i for i in range(3) if mask>>i&1]],axis=1) for mask in range(8)]).T
res=[]
for p,q in itertools.product(partitions(list(range(4))),partitions(list(range(4,8)))):
    blocks=p+q
    rate=-sum(len(b)/8*math.log2(len(b)/8) for b in blocks)
    P=np.zeros((8,8))
    for b in blocks: P[np.ix_(b,b)]=1/len(b)
    E=np.eye(8)-P
    marg=[]; joint=[]
    for B in (2,4,6):
        inds=[mask for mask in range(8) if mask&6==B]
        joint.append(np.linalg.matrix_rank(E@W[:,inds],tol=1e-9)<len(inds))
    for bit in (2,4):
        inds=[mask for mask in range(8) if mask&bit]
        marg.append(np.linalg.matrix_rank(E@W[:,inds],tol=1e-9)<len(inds))
    shap=all(np.linalg.norm(E@W[:,bit])<1e-9 for bit in (2,4))
    res.append((rate,all(marg),all(joint),shap))
assert len(res)==225
out={}
for i,key in enumerate(('conditional_marginals','conditional_joint','squared_shap_joint'),1):
    vals=[r[0] for r in res if r[i]]
    out[key]={'count':len(vals),'min_bits':min(vals)}
assert np.allclose([out[k]['min_bits'] for k in out],[1.5,2,3])
print(json.dumps(out,indent=2))

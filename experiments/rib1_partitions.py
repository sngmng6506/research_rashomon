import itertools, math, json
import numpy as np

def partitions(seq):
    if not seq:
        yield []
        return
    x,*rest=seq
    for p in partitions(rest):
        yield [[x]]+[b[:] for b in p]
        for i in range(len(p)):
            q=[b[:] for b in p]; q[i].append(x); yield q

x=np.array(list(itertools.product([-1.,1.],repeat=3)))
parts=[list(partitions(list(range(4)))),list(partitions(list(range(4,8))))]
records=[]
for p,q in itertools.product(*parts):
    blocks=p+q
    rate=-sum(len(b)/8*math.log2(len(b)/8) for b in blocks)
    A=x[:,1:]; PA=np.zeros_like(A)
    for b in blocks: PA[b]=A[b].mean(axis=0)
    retained=np.mean(PA**2,axis=0); gram=PA.T@PA/8
    assert np.min(np.linalg.eigvalsh(np.eye(2)-gram))>=-1e-12
    delta=1-np.sqrt(retained.min())
    joint_delta=1-np.sqrt(max(0.,np.linalg.eigvalsh(gram).min()))
    assert joint_delta+1e-12>=delta
    records.append((rate,delta,joint_delta))
assert len(records)==225
assert abs(min(r[0] for r in records if r[2]<1e-12)-3)<1e-12
assert abs(min(r[0] for r in records)-1)<1e-12
out={'partitions':len(records),'min_rate_by_tolerance':[]}
for d in [0,.1,.2,.3,.5,.75,1.]:
    out['min_rate_by_tolerance'].append({'delta':d,'coordinate':min(r[0] for r in records if r[1]<=d+1e-12),'joint':min(r[0] for r in records if r[2]<=d+1e-12)})
print(json.dumps(out,indent=2))

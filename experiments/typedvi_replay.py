from pathlib import Path
from dataclasses import dataclass, field
import numpy as np
import json, sys, hashlib, argparse
from collections import Counter
IMPORTANT, IRRELEVANT, STRUCTURAL, IGNORANCE = 'IMPORTANT','IRRELEVANT','STRUCTURAL','IGNORANCE'
# Accept the pinned upstream file or the exact verified function excerpt.
parser=argparse.ArgumentParser(description='Replay the TV2 function-level audit (not full-package validation).')
parser.add_argument('source',type=Path,help='typedvi v1.3 finite.py or checksum-matched excerpt')
parser.add_argument('--output',type=Path,default=Path('typedvi_audit_result.json'))
args=parser.parse_args()
raw=args.source.read_bytes()
if len(raw)==7214:
    s=raw.decode('utf-8')
else:
    blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    if blob!='33ff8612ce44b0bdc6b7c70cf0ec4a9cfb31c7ca':
        raise ValueError('Unexpected upstream Git blob; use typedvi v1.3 finite.py')
    full=raw.decode('utf-8')
    a=full.index('@dataclass\nclass FiniteResult:')
    b=full.index('\n\n# ---------------------------------------------------------------------------',a)
    s=full[a:b]
if hashlib.sha256(s.encode()).hexdigest()!='d792dd8e09fb1bac000113fd78df7b3c625a7776132f0dff28cb1d7b86cbc782':
    raise ValueError('Unexpected source excerpt')
h=2166136261
for c in s: h=((h^ord(c))*16777619)&0xffffffff
assert len(s)==7214 and h==0xcdd7fa7c
exec(compile(s,'upstream_v1.3_excerpt','exec'))
# Predefined diagnostic: same inference observations for all methods; two fixed models,
# two feature queries, 0-1 loss, exact reference f, disjoint deterministic adjacent pairs.
N=1000; REPS=200; ALPHA=.05; EPS=.0005; TAU=.1
QS=[0.,.00025,.001,.05]
ESS=np.eye(2,dtype=bool)

def generate(q,rng):
    y=rng.integers(0,2,N,dtype=np.int8)
    b=(rng.random(N)<q).astype(np.int8)
    z=y^b
    loss=np.column_stack([np.zeros(N,dtype=np.int8),b])
    perm=np.arange(N).reshape(-1,2)[:,::-1].ravel()
    imp=np.zeros((2,N//2,2))
    imp[0,:,0]=(y[perm]!=y).reshape(-1,2).mean(1)
    imp[1,:,1]=((z[perm]!=y).astype(np.int8)-b).reshape(-1,2).mean(1)
    return loss,imp

def radius(x, axis, method):
    n=x.shape[axis]; delta=ALPHA/3 # one unknown loss difference, two essential importances
    if method=='hoeffding': return 2*np.sqrt(np.log(2/delta)/(2*n))
    return np.sqrt(2*x.var(axis=axis,ddof=1)*np.log(4/delta)/n)+14*np.log(4/delta)/(3*(n-1))

def bounded(loss,imp,method):
    d=loss-loss[:,[0]]
    u=np.broadcast_to(radius(d,0,method),(2,)).copy();u[0]=0
    v=np.broadcast_to(radius(imp,1,method),(2,2)).copy();v[~ESS]=0
    out,outer,inner=_decide(imp.mean(1),v,d.mean(0),u,EPS,[TAU])
    return out[TAU],int(outer.sum()),int(inner.sum())

def upstream(loss,imp,seed):
    res=finite_verdicts(loss,imp,TAU,EPS,alpha=ALPHA,n_boot=500,rng=seed,ref=0,essential=ESS,want_n_required=True)
    return res.verdict,res.n_outer,res.n_inner

# Deterministic fixture, no rare event, alternating pair differences
loss=np.zeros((N,2),dtype=np.int8);imp=np.zeros((2,N//2,2));imp[0,:,0]=np.arange(N//2)%2;imp[1,:,1]=imp[0,:,0]
fixture={m:(upstream(loss,imp,20261202) if m=='upstream' else bounded(loss,imp,m)) for m in ['upstream','hoeffding','bernstein']}
assert fixture['upstream'][0][0]==STRUCTURAL and fixture['hoeffding'][0][0]==IGNORANCE and fixture['bernstein'][0][0]==IGNORANCE
rng=np.random.default_rng(20261202)
rows=[]
for q in QS:
    truth=[STRUCTURAL if q<=EPS else IMPORTANT,STRUCTURAL if q<=EPS else IRRELEVANT]
    # For g, marginal X2 PFI = .5-q, always > tau in these designs.
    counters={m:Counter() for m in ['upstream','hoeffding','bernstein']};zero=0;zero_wrong=0
    for i in range(REPS):
        loss,imp=generate(q,rng)
        iszero=not loss[:,1].any();zero+=iszero
        for m in counters:
            pred,outer,inner=upstream(loss,imp,int(rng.integers(2**32))) if m=='upstream' else bounded(loss,imp,m)
            counters[m]['any_wrong']+=any(a!=b and a!=IGNORANCE for a,b in zip(pred,truth))
            counters[m]['x1_'+('correct' if pred[0]==truth[0] else 'abstain' if pred[0]==IGNORANCE else 'wrong')]+=1
            counters[m]['both_correct']+=pred==truth
            if m=='upstream' and iszero and pred[0]!=truth[0] and pred[0]!=IGNORANCE:zero_wrong+=1
    rows.append(dict(q=q,truth=truth,no_event=zero,no_event_x1_wrong=zero_wrong,methods={m:dict(c) for m,c in counters.items()}))
result=dict(python=sys.version.split()[0],numpy=np.__version__,n=N,reps=REPS,alpha=ALPHA,epsilon=EPS,tau=TAU,seed=20261202,fixture=fixture,rows=rows)
print(json.dumps(result,indent=2));args.output.write_text(json.dumps(result,indent=2)+'\n')

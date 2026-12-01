"""Pinned Quantus component audit on sklearn diabetes. Not a package integration test.
Usage: python rank.py PATH_TO_PINNED_SENSITIVITY_N
"""
from __future__ import annotations
import sys, math, json, textwrap
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import scipy
from scipy.stats import pearsonr
import sklearn
from sklearn.datasets import load_diabetes
from sklearn.model_selection import train_test_split
from sklearn.linear_model import Ridge

source = Path(sys.argv[1]).read_text(encoding='utf-8')
start = source.index('    def custom_postprocess(')
end = source.index('    def evaluate_batch(')
for block, expected in [(source[start:end].rstrip(), 0x66e17623), (source[end:].rstrip(), 0x1f15574b)]:
    h = 2166136261
    for ch in block:
        h = ((h ^ ord(ch)) * 16777619) & 0xffffffff
    assert h == expected, hex(h)
    exec(compile('from __future__ import annotations\n'+textwrap.dedent(block), sys.argv[1], 'exec'), globals())
# Adapter: deterministic zero reference, scalar regression output, no attribution normalization.
warn = SimpleNamespace(warn_perturbation_caused_no_change=lambda **kw: None)
def perturb(arr, indices):
    out = arr.copy()
    np.put_along_axis(out, indices, 0., axis=1)
    return out

def corr(a,b,batched):
    assert batched
    return pearsonr(a,b,axis=1).statistic

X,y = load_diabetes(return_X_y=True)
tr,te = train_test_split(np.arange(len(y)),test_size=.4,random_state=42)
reg=Ridge(alpha=1.).fit(X[tr],y[tr])
x=X[te,None,:]
model=SimpleNamespace(shape_input=lambda a,*args,**kwargs:a.reshape(len(a),-1),predict=lambda a:reg.predict(a)[:,None])
exact=x*reg.coef_[None,None,:]
rng=np.random.default_rng(2026)
attrs={'signed':exact,'absolute':abs(exact),'shuffled':np.take_along_axis(exact,rng.random(exact.shape).argsort(axis=2),axis=2)}
# Predefined: 20 permutations, batch sizes 8,16,32,64; strict rank reversal relative to pooled reference, tolerance 1e-10.
records={}
for name,a in attrs.items():
    m=SimpleNamespace(features_in_step=1,perturb_func=perturb,n_max_percentage=.8,similarity_func=corr)
    rec=evaluate_batch(m,model,x,np.zeros(len(x),dtype=int),a)[0]
    records[name]=rec
    if name=='signed':
        np.testing.assert_allclose(rec['pred_deltas'], np.cumsum(rec['att_sums'],axis=1),atol=1e-10)

def score(rec,order,size):
    batches=[{k:v[ix] for k,v in rec.items()} for ix in (order[i:i+size] for i in range(0,len(order),size))]
    m=SimpleNamespace(features_in_step=1,n_max_percentage=.8,similarity_func=corr,evaluation_scores=batches)
    custom_postprocess(m,x)
    return float(np.mean(m.evaluation_scores))

order=np.arange(len(x))
pooled={k:score(v,order,len(x)) for k,v in records.items()}
from itertools import combinations
pairs=list(combinations(attrs,2))
rows=[]
for seed in range(20):
    order=np.random.default_rng(seed).permutation(len(x))
    for size in [8,16,32,64]:
        scores={k:score(v,order,size) for k,v in records.items()}
        flips=[f'{a}/{b}' for a,b in pairs if (scores[a]-scores[b])*(pooled[a]-pooled[b])<0 and min(abs(scores[a]-scores[b]),abs(pooled[a]-pooled[b]))>1e-10]
        rows.append({'seed':seed,'batch':size,'scores':scores,'reversals':flips})
    for k,v in records.items():
        assert abs(score(v,order,len(x))-pooled[k])<1e-10
print(json.dumps({'env':{'python':sys.version.split()[0],'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__},'train':len(tr),'test':len(te),'pooled':pooled,'rows':rows},indent=2))

"""Replay TV2/TV3 using pinned upstream code; no network or installation side effects."""
import argparse
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from scipy.stats import beta

BLOB = '33ff8612ce44b0bdc6b7c70cf0ec4a9cfb31c7ca'
HASHES = ('868b720e904cb155ccc4c4c4d8d4c8cdc47cd6dbf18fbeb45654bbb2b997fe29',
          'eb4e2137c16cf99f97880909f38333ffab01e97ff343e8fe454c6111f8f73c29')
CASES = [(0.001, 0.0005), (0.001, 0.002), (0.1, 0.05), (0.1, 0.15)]
EXPECTED = [[[37,0,63],[0,0,100],[0,1,99]], [[0,40,60],[0,0,100],[0,0,100]],
            [[0,100,0],[0,21,79],[0,100,0]], [[0,100,0],[0,26,74],[0,98,2]]]


def load_function(path, extracted=False):
    raw = Path(path).read_bytes()
    if not extracted:
        if hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest() != BLOB:
            raise ValueError('Upstream Git blob mismatch')
    s = raw.decode('utf-8')
    first = s.index('@dataclass\nclass FiniteResult')
    second = s.index('def finite_verdicts(')
    a = s[first:s.index('def _n_required(') if not extracted else second].rstrip()
    b = s[second:s.index('\n# ---------------------------------------------------------------------------', second) if not extracted else len(s)].rstrip()
    if tuple(hashlib.sha256(x.encode()).hexdigest() for x in (a,b)) != HASHES:
        raise ValueError('Extracted function hash mismatch')
    ns = dict(dataclass=dataclass, field=field, np=np)
    ns.update({k:k for k in ('IMPORTANT','IRRELEVANT','STRUCTURAL','IGNORANCE')})
    exec(compile(a+'\n\n'+b, '<verified typedvi functions>', 'exec'), ns)
    return ns['finite_verdicts']


def cp(k,n,d):
    return (0. if k==0 else beta.ppf(d/2,k,n-k+1),1. if k==n else beta.ppf(1-d/2,k+1,n-k))


def eb(a,d,w=2):
    n=len(a); mu=a.mean()
    radius=np.sqrt(2*a.var(ddof=1)*np.log(4/d)/n)+7*w*np.log(4/d)/(3*(n-1))
    return mu-radius,mu+radius


def data(x,b):
    X=np.stack((x,x^b),axis=1); loss=(X!=x[:,None]).astype(float); imp=[]
    for j in range(2):
        S=X.copy(); S[:,j]=X[np.arange(len(x))^1,j]
        imp.append(((S!=x[:,None]).astype(float)-loss).reshape(-1,2,2).mean(1))
    return loss,np.array(imp)


def alternative(loss,imp,eps,kind):
    d=.05/3; diff=loss[:,1]-loss[:,0]
    lo,hi=eb(diff,d) if kind=='EB' else cp(int(diff.sum()),len(diff),d)
    l,h=np.array([0.,lo]),np.array([0.,hi]); O=l<=min(h)+eps; I=h<=min(l)+eps
    pl,ph=np.zeros((2,2)),np.zeros((2,2))
    for j in range(2): pl[j,j],ph[j,j]=eb(imp[j,:,j],d)
    v=[]
    for a,b in zip(pl,ph):
        if a[O].min()>.1: v.append('IMPORTANT')
        elif b[O].max()<=.1: v.append('IRRELEVANT')
        elif I.any() and (b[I]<=.1).any() and (a[I]>.1).any(): v.append('STRUCTURAL')
        else: v.append('IGNORANCE')
    return v


def replay(f):
    def original(loss,imp,eps,seed):
        return f(loss,imp,.1,eps,rng=seed,ref=0,essential=np.eye(2,dtype=bool),want_n_required=False)
    loss,imp=data(np.tile([0,1,0,0],250),np.zeros(1000,dtype=int))
    d=original(loss,imp,.0005,20261202)
    assert d.verdict==['STRUCTURAL']*2 and d.n_inner==d.n_outer==2 and d.info['crit_loss']==0
    for kind in ('EB','CP'): assert alternative(loss,imp,.0005,kind)==['IGNORANCE']*2
    rng=np.random.default_rng(2026120202); rows=[]
    for q,eps in CASES:
        truth=['IMPORTANT','IRRELEVANT'] if q>eps else ['STRUCTURAL']*2
        counts=np.zeros((3,3),int); zero=0
        for _ in range(100):
            x=rng.integers(0,2,1000); b=(rng.random(1000)<q).astype(int)
            zero+=int(not b.any()); loss,imp=data(x,b)
            vs=[original(loss,imp,eps,int(rng.integers(0,2**32))).verdict,
                alternative(loss,imp,eps,'EB'),alternative(loss,imp,eps,'CP')]
            for j,v in enumerate(vs):
                counts[j]+=[any(a!=t and a!='IGNORANCE' for a,t in zip(v,truth)),v==truth,'IGNORANCE' in v]
        rows.append(dict(q=q,eps=eps,zero=zero,counts=counts.tolist()))
    assert [r['counts'] for r in rows]==EXPECTED
    assert [r['zero'] for r in rows]==[37,40,0,0]
    return rows


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',help='Pinned typedvi v1.3 finite.py')
    p.add_argument('--extracted',action='store_true',help='Use a local exact extraction of both audited sections')
    a=p.parse_args()
    print(json.dumps(replay(load_function(a.source,a.extracted)),indent=2))

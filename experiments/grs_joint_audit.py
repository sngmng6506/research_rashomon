"""Pinned upstream components; independent reproduction of joint mask table.
Usage: python grs_joint_audit.py /path/to/upstream/src/generalized_rashomon_set
Requires sibling grs_component_audit.py and numpy.
"""
import hashlib
import importlib.util
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from grs_component_audit import load_search, Space, mse

COMBO_SHA = '063c099f3047eb41b675776a5879386d8236d2fc'

def load_combos(path):
    data = Path(path).read_bytes()
    sha = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
    assert sha == COMBO_SHA, sha
    spec = importlib.util.spec_from_file_location('_pinned_combos', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.interaction_combos

def audit(search, combos):
    z = np.array(list(itertools.product([-1., 1.], repeat=3)))
    rows = []
    for name, rho, b, eps in [
        ('correlated_zero', .99, [1., 0.], .04),
        ('independent_dense', 0., [np.sqrt(.55), np.sqrt(.45)], (.1/.85)**2),
        ('correlated_dense', .99, [1., .1], .04),
    ]:
        b = np.array(b)
        X = np.column_stack([z[:,0], rho*z[:,0]+np.sqrt(1-rho*rho)*z[:,1]])
        y = X @ b + z[:,2]
        S = X.T @ X / len(X)
        c = S @ b
        v = np.array([c[0], -c[1]])
        base = mse(y, X @ b)
        full_min = 2*(v @ b - np.sqrt(eps*(v @ np.linalg.solve(S,v))))
        for delta in [.1,.05,.02,.01]:
            g = np.linspace(0,1,round(1/delta)+1)
            masks = np.empty((2,len(g),2))
            for j,s in itertools.product(range(2),range(2)):
                tr = search(lambda x: x@b, mse, Space(), X, y, j,s,base,eps,g,stall_tol=1e-9)
                masks[j,:,s] = tr.masks
                assert np.all(tr.losses <= base+eps*g+1e-10)
            valid = []
            normalized = []
            total = 0
            for _, a, s in combos(2,delta,(1.,)):
                beta = b*np.array([masks[j,a[j],s[j]] for j in range(2)])
                h = beta-b
                e = float(h@S@h)
                assert abs(mse(y,X@beta)-base-e)<1e-10
                assert h@h <= eps+1e-10
                xp = np.repeat(X,len(X),axis=0)
                p = []
                for j in range(2):
                    xx = xp.copy()
                    xx[:,j] = np.tile(X[:,j],len(X))
                    p.append(mse(np.repeat(y,len(X)),xx@beta)-mse(y,X@beta))
                assert abs(p[0]-p[1]-2*(v@beta))<1e-10
                total += 1
                if e <= eps+1e-12:
                    valid.append(float(v@beta*2))
                if e>1e-15:
                    bb = b+h*np.sqrt(eps/e)
                    assert abs(mse(y,X@bb)-base-eps)<1e-10
                    normalized.append(float(v@bb*2))
            row = dict(case=name,delta=delta,total=total,valid=len(valid),
                       valid_min=min(valid), normalized_min=min(normalized),full_min=float(full_min),
                       euclidean_lower=float(2*(v@b-np.sqrt(eps)*np.linalg.norm(v))))
            assert row['valid_min'] >= row['euclidean_lower']-1e-9
            assert row['normalized_min'] >= full_min-1e-9
            if name=='independent_dense':
                assert row['valid_min']<0
            if name=='correlated_dense':
                assert row['valid_min']>0>row['normalized_min']
            rows.append(row)
    return {'search_sha':'12e61f0b83cb7666f33b5bfaf88af590c1a51d62', 'combo_sha':COMBO_SHA,
            'numpy':np.__version__, 'rows':rows}

if __name__=='__main__':
    p=Path(sys.argv[1])
    print(json.dumps(audit(load_search(p/'_search.py'),load_combos(p/'_combinatorics.py')),indent=2))

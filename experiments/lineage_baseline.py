"""CF5 exploratory clone-weighted Brier baseline; final split stays unscored."""
import argparse
import hashlib
import json
import platform
import warnings

import h5py
import numpy as np
import scipy
import sklearn
from scipy import sparse
from sklearn.linear_model import Ridge

SEED = 20261203
CAP = 0.01
WIDTHS = (256, 1024)
LAMBDAS = (0.01, 0.1, 1.0)
EXPECTED = '16607046cd2550dbcdb33c24c58e5b8852c5558f7b52a437e0ae20b0137ef881'


def simplex(z):
    u = np.sort(z, axis=1)[:, ::-1]
    d = (np.cumsum(u, axis=1) - 1) / np.arange(1, z.shape[1]+1)
    rho = (u > d).sum(axis=1) - 1
    return np.maximum(z - d[np.arange(len(z)), rho, None], 0)


def weights(ids):
    _, inv, counts = np.unique(ids, return_inverse=True, return_counts=True)
    return 1.0 / counts[inv]


def risk(p, q, w):
    assert p.shape == q.shape and np.allclose(p.sum(1), 1) and np.all(p >= 0)
    assert np.allclose(q.sum(1), 1) and np.all(q >= 0)
    return float(np.average(np.sum((p-q)**2, axis=1), weights=w))


def run(path, observer=None):
    with open(path, 'rb') as f:
        sha = hashlib.file_digest(f, 'sha256').hexdigest()
    if sha != EXPECTED:
        raise ValueError('Unexpected data version; audit before reuse')
    with h5py.File(path, 'r') as f:
        def cat(name):
            a = f['obs/' + name]
            return f[a.attrs['categories']].asstr()[:][a[:]]
        day, state = cat('time_info').astype(int), cat('state_info')
        cl = f['obsm/X_clone']
        ids = cl['indices'][:]
        assert np.all(np.diff(cl['indptr'][:]) == 1) and np.all(cl['data'][:] == 1)
        early = (day == 2) & (state == 'undiff')
        late = day == 6
        cohort = np.intersect1d(ids[early], ids[late])
        classes = f[f['obs/state_info'].attrs['categories']].asstr()[:]
        order = np.random.default_rng(SEED).permutation(cohort)
        a, b = int(.6*len(order)), int(.8*len(order))
        groups = np.split(order, [a,b])
        assert sum(map(len,groups)) == len(np.unique(np.concatenate(groups)))
        # Only train/dev rows and outcomes are materialized; no test score.
        x = f['X']; ptr = x['indptr'][:]; n_genes = int(x.attrs['shape'][1])
        parts = []
        for group in groups[:2]:
            ix = np.flatnonzero(early & np.isin(ids, group))
            data, col, ip = [], [], [0]
            for i in ix:
                sl = slice(ptr[i], ptr[i+1]); data.append(x['data'][sl]); col.append(x['indices'][sl]); ip.append(ip[-1]+len(data[-1]))
            mat = sparse.csr_matrix((np.log1p(np.concatenate(data).astype(float)), np.concatenate(col), ip), shape=(len(ix),n_genes))
            q = np.zeros((int(ids.max())+1,len(classes)))
            j = late & np.isin(ids,group)
            for k, c in enumerate(classes):
                np.add.at(q[:,k],ids[j & (state == c)],1)
            q = q[ids[ix]]; q /= q.sum(1,keepdims=True)
            parts.append((mat,q,weights(ids[ix])))
            dev_ids = ids[ix].copy()
    (xt,qt,wt),(xv,qv,wv) = parts
    mu = np.asarray(xt.T @ wt).ravel()/wt.sum()
    var = np.maximum(np.asarray(xt.power(2).T @ wt).ravel()/wt.sum()-mu**2,0)
    features = np.argsort(-var,kind='stable')
    prior = np.average(qt,axis=0,weights=wt)
    rows = [{'name':'constant','dev_risk':risk(np.broadcast_to(prior,qv.shape),qv,wv)}]
    for width in WIDTHS:
        j = features[:width]
        assert (var[j]>0).all()
        t = (xt[:,j].toarray()-mu[j])/np.sqrt(var[j])
        v = (xv[:,j].toarray()-mu[j])/np.sqrt(var[j])
        for lam in LAMBDAS:
            model = Ridge(alpha=lam*wt.sum(),solver='cholesky')
            model.fit(t,qt,sample_weight=wt)
            p = simplex(model.predict(v))
            name = f'ridge_{width}_{lam}'
            rows.append({'name':name, 'dev_risk':risk(p,qv,wv)})
            if observer is not None:
                observer(name, p.copy(), qv.copy(), wv.copy(), dev_ids.copy())
    best = min(r['dev_risk'] for r in rows)
    for r in rows:
        r['eligible_dev'] = r['dev_risk'] <= best+CAP
    # Known-answer metric, projection and clone weighting checks.
    assert np.allclose(simplex(np.array([[2.,-1.],[.4,.6]])),[[1,0],[.4,.6]])
    assert risk(np.array([[1.,0.]]),np.array([[0.,1.]]),np.ones(1)) == 2
    assert np.allclose(weights(np.array([0,0,1])),[.5,.5,1])
    return {'sha256':sha,'seed':SEED,'cap':CAP,'classes':classes.tolist(),
            'clone_counts':list(map(len,groups)), 'early_cell_counts':[int((early & np.isin(ids,g)).sum()) for g in groups],
            'split_sha256':hashlib.sha256(order.astype('<i8').tobytes()).hexdigest(),
            'train_dev_weight_sums':[float(wt.sum()),float(wv.sum())],
            'models':rows,'best_dev':min(rows,key=lambda r:r['dev_risk'])['name'],
            'test_scored':False,'versions':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'h5py':h5py.__version__}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('h5ad')
    print(json.dumps(run(parser.parse_args().h5ad),indent=2,allow_nan=False))

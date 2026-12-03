"""CF6 exploratory dev-only error-ranking; no final-set scoring."""
import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler
from lineage_baseline import run, risk


def retained(loss, score, w, coverage):
    """Keep low predicted loss; split boundary ties proportionally by weight."""
    ix = np.argsort(score, kind='stable')
    z, e, v = score[ix], loss[ix], w[ix]
    ends = np.r_[np.flatnonzero(np.diff(z)), len(z)-1]
    starts = np.r_[0, ends[:-1]+1]
    mass = np.add.reduceat(v, starts)
    total = np.add.reduceat(v*e, starts)
    target = coverage*v.sum()
    keep = np.clip(target - np.r_[0, np.cumsum(mass)[:-1]], 0, mass)
    return float(np.sum(total*keep/mass)/target)


def oof(x, y, w, groups):
    out = np.full(len(y), np.nan)
    for tr, va in GroupKFold(n_splits=5).split(x, y, groups):
        assert not np.intersect1d(groups[tr], groups[va]).size
        s = StandardScaler().fit(x[tr], sample_weight=w[tr])
        model = Ridge(alpha=w[tr].sum()).fit(s.transform(x[tr]), y[tr], sample_weight=w[tr])
        out[va] = model.predict(s.transform(x[va]))
    assert np.isfinite(out).all()
    return out


def main(path, reference):
    cache = {}
    replay = run(path, lambda name, *args: cache.update({name: args}))
    ref = json.loads(Path(reference).read_text())
    assert replay['split_sha256'] == ref['split_sha256']
    assert [r['name'] for r in replay['models']] == [r['name'] for r in ref['models']]
    assert [r['eligible_dev'] for r in replay['models']] == [r['eligible_dev'] for r in ref['models']]
    delta = max(abs(a['dev_risk']-b['dev_risk']) for a,b in zip(replay['models'],ref['models']))
    assert delta < 1e-10
    p,q,w,g = cache['ridge_256_1.0']
    r,q2,w2,g2 = cache['ridge_1024_1.0']
    assert np.array_equal(q,q2) and np.array_equal(w,w2) and np.array_equal(g,g2)
    loss = ((p-q)**2).sum(1)
    other = ((r-q)**2).sum(1)
    d = ((p-r)**2).sum(1)
    mean = (p+r)/2
    assert np.allclose(((mean-q)**2).sum(1), (loss+other)/2-d/4)
    conf = 1-p.max(1)
    entropy = -np.sum(p*np.log(np.maximum(p,1e-300)),axis=1)
    x = np.column_stack([conf,entropy,1-(p*p).sum(1)])
    scores = {'confidence':conf,'entropy':entropy,'disagreement':d,
              'calibrated_confidence':oof(x,loss,w,g),
              'calibrated_plus_disagreement':oof(np.column_stack([x,d]),loss,w,g)}
    rows = {name:{'risk50':retained(loss,s,w,.5),'risk80':retained(loss,s,w,.8)} for name,s in scores.items()}
    for name in ('calibrated_confidence','calibrated_plus_disagreement'):
        rows[name]['error_prediction_mse']=float(np.average((scores[name]-loss)**2,weights=w))
    assert retained(np.array([0.,2.]),np.array([1.,1.]),np.ones(2),.5)==1
    assert retained(np.array([0.,2.]),np.array([0.,1.]),np.ones(2),.5)==0
    assert np.isclose(retained(loss,conf,w,1.),np.average(loss,weights=w))
    return {'replay_max_delta':delta,'data_sha256':replay['sha256'],'split_sha256':replay['split_sha256'],
            'dev_cells':len(p),'dev_clones':len(np.unique(g)),'reference_risk':risk(p,q,w),
            'other_risk':risk(r,q,w),'mean_risk':risk(mean,q,w),'mean_squared_disagreement':float(np.average(d,weights=w)),
            'top_state_disagreement':float(np.average(p.argmax(1)!=r.argmax(1),weights=w)),
            'scores':rows,'test_scored':False}


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('h5ad'); ap.add_argument('reference')
    args=ap.parse_args()
    print(json.dumps(main(args.h5ad,args.reference),indent=2,allow_nan=False))

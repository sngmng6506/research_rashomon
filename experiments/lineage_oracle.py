"""CF7 development-only oracle diagnostic, not a deployable selector."""
import argparse
import json
from pathlib import Path

import numpy as np
from lineage_baseline import run


def diagnostics(p, r, q, w):
    a = r-p
    d = np.sum(a*a, axis=1)
    ep = np.sum((p-q)**2, axis=1)
    er = np.sum((r-q)**2, axis=1)
    contrast = er-ep
    b = np.sum(r*r-p*p, axis=1)
    lo = b-2*a.max(axis=1)
    hi = b-2*a.min(axis=1)
    assert np.all(contrast >= lo-1e-12) and np.all(contrast <= hi+1e-12)
    assert np.all(-d >= lo-1e-12) and np.all(d <= hi+1e-12)
    t = np.clip(np.divide(np.sum((q-p)*a, axis=1), d,
                          out=np.zeros_like(d), where=d>0), 0, 1)
    mean_loss = np.sum(((p+r)/2-q)**2, axis=1)
    oracle = np.sum((p+t[:,None]*a-q)**2, axis=1)
    select = np.minimum(ep, er)
    assert np.all(oracle <= mean_loss+1e-12) and np.all(oracle <= select+1e-12)
    avg = lambda z: float(np.average(z, weights=w))
    assert np.allclose(mean_loss-select, np.abs(contrast)/2-d/4)
    return {'reference_risk':avg(ep), 'other_risk':avg(er), 'mean_risk':avg(mean_loss),
            'oracle_selector_risk':avg(select), 'oracle_segment_risk':avg(oracle),
            'other_strictly_better_mass':avg(contrast < -1e-12),
            'reference_strictly_better_mass':avg(contrast > 1e-12),
            'mean_beats_both_mass':avg(mean_loss < select-1e-12),
            'oracle_interior_mass':avg((t>1e-12)&(t<1-1e-12)),
            'mean_abs_loss_contrast':avg(np.abs(contrast)),
            'mean_disagreement':avg(d),
            'mean_contrast_interval_width':avg(hi-lo),
            'sign_unidentified_mass':avg((lo < -1e-12)&(hi > 1e-12))}


def main(path, reference):
    cache = {}
    replay = run(path, lambda name, *args: cache.update({name: args}))
    ref = json.loads(Path(reference).read_text())
    assert replay['sha256'] == ref['sha256'] and replay['split_sha256'] == ref['split_sha256']
    assert [x['name'] for x in replay['models']] == [x['name'] for x in ref['models']]
    delta = max(abs(x['dev_risk']-y['dev_risk']) for x,y in zip(replay['models'],ref['models']))
    assert delta < 1e-10
    p,q,w,g = cache['ridge_256_1.0']; r,q2,w2,g2 = cache['ridge_1024_1.0']
    assert np.array_equal(q,q2) and np.array_equal(w,w2) and np.array_equal(g,g2)
    # Known answers: identical models; opposite vertices with midpoint target;
    # opposite vertices with endpoint target.
    z = np.array([[1.,0.]]); v = np.array([[0.,1.]])
    same = diagnostics(z,z,v,np.ones(1)); assert same['oracle_segment_risk']==2 and same['sign_unidentified_mass']==0
    mid = diagnostics(z,v,(z+v)/2,np.ones(1)); assert mid['oracle_segment_risk']==0 and mid['oracle_selector_risk']==.5 and mid['mean_beats_both_mass']==1
    end = diagnostics(z,v,v,np.ones(1)); assert end['oracle_selector_risk']==0 and end['oracle_segment_risk']==0 and end['mean_risk']==.5
    return {'data_sha256':replay['sha256'],'split_sha256':replay['split_sha256'],
            'replay_max_delta':delta,'dev_cells':len(p),'dev_clones':len(np.unique(g)),
            'diagnostics':diagnostics(p,r,q,w),'test_scored':False}


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('h5ad'); ap.add_argument('reference'); args=ap.parse_args()
    print(json.dumps(main(args.h5ad,args.reference),indent=2,allow_nan=False))

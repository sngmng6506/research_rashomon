"""Conditional cluster-resampling sensitivity of previously selected CF6/8 scores."""
import argparse
import json
from pathlib import Path

import numpy as np
from lineage_baseline import run
from lineage_disagreement import retained

B = 2000
SEED = 20261203


def audit(p, r, q, w, g):
    comp = np.sum((p-q)**2, axis=1)
    obs = comp + 1-np.sum(q*q, axis=1)
    confidence = 1-p.max(1)
    entropy = -np.sum(p*np.log(np.maximum(p, 1e-300)), axis=1)
    disagreement = np.sum((p-r)**2, axis=1)
    comparisons = {
        'disagreement_minus_confidence_comp50': (comp, disagreement, confidence, .5),
        'disagreement_minus_confidence_comp80': (comp, disagreement, confidence, .8),
        'entropy_minus_confidence_comp50': (comp, entropy, confidence, .5),
        'entropy_minus_confidence_obs50': (obs, entropy, confidence, .5),
    }
    clones, inv = np.unique(g, return_inverse=True)
    assert np.allclose(np.bincount(inv, weights=w), 1)
    def diff(ww, comparison):
        e, a, b, c = comparison
        keep = ww > 0
        return retained(e[keep], a[keep], ww[keep], c)-retained(e[keep], b[keep], ww[keep], c)
    point = {k: diff(w, v) for k,v in comparisons.items()}
    draws = {k: [] for k in comparisons}
    rng = np.random.default_rng(SEED)
    for _ in range(B):
        multiplicity = np.bincount(rng.integers(len(clones), size=len(clones)), minlength=len(clones))
        ww = w * multiplicity[inv]
        assert np.isclose(ww.sum(), len(clones))
        for k, v in comparisons.items():
            draws[k].append(diff(ww, v))
    assert all(np.isfinite(v).all() for v in map(np.asarray, draws.values()))
    return {k: {'point': point[k], 'percentile_2_5_97_5': np.quantile(v,[.025,.975]).tolist(),
                'positive_fraction': float(np.mean(np.asarray(v)>0))} for k,v in draws.items()}


def main(path, reference):
    cache = {}
    replay = run(path, lambda name,*args: cache.update({name:args}))
    ref = json.loads(Path(reference).read_text())
    assert replay['sha256'] == ref['data_sha256'] and replay['split_sha256'] == ref['split_sha256']
    p,q,w,g = cache['ridge_256_1.0']; r,q2,w2,g2 = cache['ridge_1024_1.0']
    assert np.array_equal(q,q2) and np.array_equal(w,w2) and np.array_equal(g,g2)
    results = audit(p,r,q,w,g)
    for name,target,a,c in [('disagreement_minus_confidence_comp50','composition','disagreement','risk50'),
                            ('disagreement_minus_confidence_comp80','composition','disagreement','risk80'),
                            ('entropy_minus_confidence_comp50','composition','entropy','risk50'),
                            ('entropy_minus_confidence_obs50','observation_brier','entropy','risk50')]:
        rows=ref['retention'][target]
        assert abs(results[name]['point']-(rows[a][c]-rows['confidence'][c]))<1e-10
    return {'data_sha256': replay['sha256'], 'split_sha256': replay['split_sha256'],
            'dev_clones': len(np.unique(g)), 'dev_cells':len(g), 'bootstrap_draws':B,'seed':SEED,
            'differences':results,'test_scored':False,
            'scope':'Exploratory fixed-score clone-resampling intervals, not post-selection or batch-aware confidence intervals.'}


if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('h5ad');ap.add_argument('reference');args=ap.parse_args()
    print(json.dumps(main(args.h5ad,args.reference),indent=2,allow_nan=False))

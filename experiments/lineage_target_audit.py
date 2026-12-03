"""CF8 target sensitivity of fixed CF6 development scores; no test access."""
import argparse
import json
from pathlib import Path

import numpy as np
from lineage_baseline import run
from lineage_disagreement import oof, retained


def audit(p, r, q, w, g):
    comp = ((p-q)**2).sum(1)
    diversity = 1-(q*q).sum(1)
    obs = comp+diversity
    direct = (q*((p*p).sum(1)[:,None]+1-2*p)).sum(1)
    assert np.allclose(obs,direct)
    call = 1-q[np.arange(len(q)),p.argmax(1)]
    conf = 1-p.max(1)
    ent = -np.sum(p*np.log(np.maximum(p,1e-300)),axis=1)
    d = ((p-r)**2).sum(1)
    x = np.column_stack([conf,ent,1-(p*p).sum(1)])
    scores = {'confidence':conf,'entropy':ent,'disagreement':d,
              'calibrated_confidence':oof(x,comp,w,g),
              'calibrated_plus_disagreement':oof(np.column_stack([x,d]),comp,w,g)}
    targets = {'composition':comp,'observation_brier':obs,'observed_call_error':call,'diversity':diversity}
    return {'full_risk':{k:float(np.average(v,weights=w)) for k,v in targets.items()},
            'retention':{k:{s:{'risk50':retained(v,z,w,.5),'risk80':retained(v,z,w,.8)} for s,z in scores.items()} for k,v in targets.items()}}


def main(path, reference):
    cache = {}
    replay = run(path,lambda name,*args:cache.update({name:args}))
    ref = json.loads(Path(reference).read_text())
    assert replay['sha256']==ref['data_sha256'] and replay['split_sha256']==ref['split_sha256']
    p,q,w,g = cache['ridge_256_1.0']; r,q2,w2,g2 = cache['ridge_1024_1.0']
    assert np.array_equal(q,q2) and np.array_equal(w,w2) and np.array_equal(g,g2)
    # Equal composition prediction for pure and mixed targets, different individual-label risk.
    z = np.array([[1.,0.],[.5,.5]])
    assert np.allclose(((z-z)**2).sum(1),[0,0])
    assert np.allclose(1-(z*z).sum(1),[0,.5])
    out = audit(p,r,q,w,g)
    delta = max(abs(out['retention']['composition'][k][c]-v[c]) for k,v in ref['scores'].items() for c in ('risk50','risk80'))
    assert delta<1e-10
    for k in out['retention']['composition']:
        for c in ('risk50','risk80'):
            a=out['retention']; assert np.isclose(a['observation_brier'][k][c],a['composition'][k][c]+a['diversity'][k][c])
    return {'data_sha256':replay['sha256'],'split_sha256':replay['split_sha256'], 'cf6_retention_max_delta':delta,'dev_cells':len(p),'dev_clones':len(np.unique(g)), **out,'test_scored':False}


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('h5ad'); ap.add_argument('reference'); args=ap.parse_args()
    print(json.dumps(main(args.h5ad,args.reference),indent=2,allow_nan=False))

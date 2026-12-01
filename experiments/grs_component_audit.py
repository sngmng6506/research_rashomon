"""Run pinned upstream greedy_mask_search with a minimal, explicit MSE adapter.
Usage: python audit.py /path/to/upstream/src/generalized_rashomon_set/_search.py
No upstream package installation required; numpy is required.
"""
import hashlib
import importlib.util
import itertools
import json
import sys
import types
from pathlib import Path

import numpy as np

EXPECTED = '12e61f0b83cb7666f33b5bfaf88af590c1a51d62'


def load_search(path):
    data = Path(path).read_bytes()
    sha = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
    if sha != EXPECTED:
        raise ValueError(f'Upstream blob mismatch: {sha}')
    package = types.ModuleType('_pinned_grs_audit')
    package.__path__ = []
    sys.modules[package.__name__] = package
    attribution = types.ModuleType(package.__name__ + '._attribution')
    attribution.model_loss = lambda predictor, loss, X, y: loss(y, predictor(X))
    sys.modules[attribution.__name__] = attribution
    spec = importlib.util.spec_from_file_location(package.__name__ + '._search', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.greedy_mask_search


class Space:
    def apply_mask(self, X, features, factors):
        result = np.array(X, copy=True)
        result[:, list(features)] *= np.asarray(factors, dtype=result.dtype)
        return result


def mse(y, q):
    return float(np.mean((y - q) ** 2))


def audit(search):
    z = np.array(list(itertools.product([-1., 1.], repeat=3)))
    rows = []
    for name, rho, ref, eps in [
        ('correlated_zero', .99, [1., 0.], .04),
        ('independent_dense', 0., [np.sqrt(.55), np.sqrt(.45)], (.1 / .85) ** 2),
    ]:
        X = np.column_stack([z[:, 0], rho*z[:, 0]+np.sqrt(1-rho*rho)*z[:, 1]])
        ref = np.array(ref)
        y = X @ ref + z[:, 2]
        S = X.T @ X / len(X)
        c = X.T @ y / len(X)
        assert np.allclose(S, [[1, rho], [rho, 1]])
        assert np.allclose(c, S @ ref)
        base = mse(y, X @ ref)
        assert abs(base-1) < 1e-12

        def pfi(beta):
            orig = mse(y, X @ beta)
            switched = []
            for j in range(2):
                xp = np.repeat(X, len(X), axis=0)
                xp[:, j] = np.tile(X[:, j], len(X))
                switched.append(mse(np.repeat(y, len(X)), xp @ beta)-orig)
            return np.array(switched)

        traces = []
        ps = []
        for feature in range(2):
            for direction in range(2):
                tr = search(lambda a: a @ ref, mse, Space(), X, y, feature, direction,
                            base, eps, np.linspace(0, 1, 11), stall_tol=1e-9)
                for t, mask, loss in zip(np.linspace(0, 1, 11), tr.masks, tr.losses):
                    beta = ref.copy()
                    beta[feature] *= mask
                    assert loss <= base+t*eps+1e-10
                    assert abs(mse(y, X @ beta)-loss) < 1e-10
                    ps.append(pfi(beta))
                traces.append(dict(feature=feature, direction=direction,
                                   insensitive=bool(tr.insensitive), final_mask=float(tr.masks[-1]),
                                   final_excess=float(tr.losses[-1]-base)))
        ps = np.array(ps)
        # Cross terms in two singleton marginal PFI scores cancel exactly.
        v = np.array([c[0], -c[1]])
        u = np.linalg.solve(S, v)
        witness = ref-np.sqrt(eps)*u/np.sqrt(v @ u)
        full_min = float(2*(v @ ref-np.sqrt(eps)*np.sqrt(v @ u)))
        p = pfi(witness)
        assert abs(mse(y, X @ witness)-base-eps) < 1e-10
        assert abs(p[0]-p[1]-full_min) < 1e-10
        assert np.min(ps[:, 0]-ps[:, 1]) > 0 > full_min
        # Dense independent case: both coefficients nonzero, joint masking represents witness exactly.
        joint_mask = None if np.any(ref == 0) else (witness/ref).tolist()
        if joint_mask is not None:
            assert np.allclose(Space().apply_mask(X, [0,1], joint_mask) @ ref, X @ witness)
            exact_widths = 4*np.sqrt(eps)*np.abs(ref)
            assert np.allclose(np.ptp(ps, axis=0), exact_widths, atol=.002)
        rows.append(dict(case=name, rho=rho, epsilon=eps, count=len(ps),
                         sample_min_contrast=float(np.min(ps[:,0]-ps[:,1])),
                         sample_fer=float(np.ptp(ps,axis=0).sum()),
                         full_min_contrast=full_min, witness=witness.tolist(),
                         witness_pfi=p.tolist(), joint_mask=joint_mask, traces=traces))
    return {'upstream_blob': EXPECTED, 'numpy': np.__version__, 'rows': rows}


if __name__ == '__main__':
    print(json.dumps(audit(load_search(sys.argv[1])), indent=2))

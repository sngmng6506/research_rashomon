"""Algebraic support-enumeration checks; no empirical ML benchmark."""
from itertools import combinations
import numpy as np

for k in range(2, 9):
    A = np.zeros((k + 1, 2*k))
    A[0] = 1
    for i in range(k):
        A[i+1, 2*i:2*i+2] = [1, -1]
    pairs = [(2*i, 2*i+1) for i in range(k)]
    for delta in (0., .01, .5, 2.):
        M = A.T @ A + delta*np.eye(2*k)
        losses = {}
        for size in (0, 1, 2):
            for s in combinations(range(2*k), size):
                losses[s] = 1 - np.ones(size) @ np.linalg.solve(M[np.ix_(s,s)], np.ones(size)) if size else 1.
        opt = delta/(2+delta)
        gap = 2/((2+delta)*(3+delta))
        assert np.isclose(min(losses.values()), opt)
        for s, loss in losses.items():
            if s in pairs:
                assert np.isclose(loss, opt)
            elif len(s)==2:
                assert np.isclose(loss, opt+gap)
            else:
                assert loss >= opt+gap-1e-10
        good = [s for s, loss in losses.items() if loss <= opt+gap/2]
        assert good == pairs
    minimal = [s for s in combinations(range(2*k), k) if all(set(s).intersection(e) for e in pairs)]
    assert len(minimal)==2**k
    print(f'k={k}: {len(pairs)} supports, {len(minimal)} minimal clauses; 4 noise levels PASS')

"""Deterministic algebra checks; no statistical coverage or ML benchmark."""
import itertools
import math
import random


def threshold(loss, edges):
    return min(max(loss[i], loss[j]) for i, j in edges)-min(loss)


def certificate(loss, edges, a, b):
    # Strict order sufficient for the identified bottleneck.
    early = {i for i, x in enumerate(loss) if x < loss[b]}
    return (a in early and all(loss[a] < x for i, x in enumerate(loss) if i != a)
            and all(not (i in early and j in early) for i, j in edges)
            and any((i == b and j in early) or (j == b and i in early) for i,j in edges)
            and all(loss[b] != x for i,x in enumerate(loss) if i != b))


def run():
    rng = random.Random(20261130)
    checked = 0
    for _ in range(300):
        m = rng.randrange(2, 10)
        phi = [rng.randrange(10) for _ in range(m)]
        edges = [(i,j) for i,j in itertools.combinations(range(m),2) if abs(phi[i]-phi[j]) >= 2]
        if not edges:
            continue
        loss = rng.sample(range(0, 100, 3),m)
        a = min(range(m),key=loss.__getitem__)
        b = min((max((i,j),key=loss.__getitem__) for i,j in edges),key=loss.__getitem__)
        assert certificate(loss,edges,a,b)
        assert threshold(loss,edges) == loss[b]-loss[a]
        perturbed = [x+rng.uniform(-1,1) for x in loss]
        assert certificate(perturbed,edges,a,b)
        assert math.isclose(threshold(perturbed,edges),perturbed[b]-perturbed[a])
        # Paired excess-risk intervals, here deterministic perturbations of exact values.
        e = [x-min(loss) for x in loss]
        lo = [max(0,x-2) for x in e]; hi = [x+2 for x in e]
        assert min(max(lo[i],lo[j]) for i,j in edges) <= threshold(perturbed,edges) <= min(max(hi[i],hi[j]) for i,j in edges)
        checked += 1
    # Mixture chi-square identity from explicit enumeration of n x K Bernoulli arrays.
    mix_checks=0
    for k,n in ((2,2),(3,2),(2,3),(4,2)):
        for h in (.05,.15,.25):
            chi=0.
            for bits in itertools.product((0,1),repeat=k*n):
                lr = sum(math.prod(1-2*h if bits[t*k+j] else 1+2*h for t in range(n)) for j in range(k))/k
                chi+=(lr-1)**2/2**(k*n)
            assert math.isclose(chi,((1+4*h*h)**n-1)/k,rel_tol=1e-10,abs_tol=1e-12)
            mix_checks+=1
    print(f'PASS: {checked} finite graph instances; {mix_checks} exact mixture enumerations')


if __name__ == '__main__':
    run()

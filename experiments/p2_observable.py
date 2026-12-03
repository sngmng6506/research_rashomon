from fractions import Fraction as F
from itertools import product


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def sub(x, y):
    return tuple(a-b for a, b in zip(x, y))


def scale(a, x):
    return tuple(a*b for b in x)


def project(m, qs):
    # Exact Gram-Schmidt; handles zero and duplicate directions.
    basis = []
    for q in qs:
        u = tuple(map(F, q))
        for v in basis:
            u = sub(u, scale(dot(u, v)/dot(v, v), v))
        if dot(u, u):
            basis.append(u)
    return tuple(sum((dot(m, v)/dot(v, v)*v[i] for v in basis), F(0))
                 for i in range(len(m)))


checks = cases = 0
qs_pool = list(product([-1, 0, 1], repeat=3))
# Orthonormal coordinates in the feature-residual space.
for q1, q2 in product(qs_pool, repeat=2):
    for m in [(1, 2, -1), (0, 0, 0), (-1, 1, 2)]:
        p = project(m, (q1, q2))
        L = dot(p, p)
        M = dot(sub(m, p), sub(m, p))
        J = dot(m, m)
        assert J == L+M; checks += 1
        scores = []
        errs = []
        for q in (q1, q2):
            T = dot(q, q)
            b = dot(m, q)
            H = 2*b-T
            E = dot(sub(m, q), sub(m, q))
            assert E == J-H; checks += 1
            assert E == M+dot(sub(p, q), sub(p, q)); checks += 1
            assert L-H == dot(sub(p, q), sub(p, q)); checks += 1
            if T:
                alpha = F(b, T)
                assert dot(sub(m, scale(alpha, q)), sub(m, scale(alpha, q))) == J-F(b*b, T)
                checks += 1
            scores.append(H)
            errs.append(E)
        assert errs[0]-errs[1] == scores[1]-scores[0]; checks += 1
        assert project(m, (scale(F(2, 3), q1), scale(F(5), q2))) == p; checks += 1
        cases += 1
# Conditional nuisance moment identity under a dependent finite design.
rows = [(x, w) for x, w in product([-1, 1], repeat=2)]
for rho, a, c, da0, da1, dc0, dc1 in product(
        [F(0), F(1, 2), F(1)], [-1, 1], [-1, 1], [-1, 0, 1],
        [-1, 0, 1], [-1, 0, 1], [-1, 0, 1]):
    probs = [(1+rho*x*w)/4 for x, w in rows]
    f = [a*x+w for x, w in rows]
    y = [c*x+2*w for x, w in rows]
    af = [a*rho*w+w for _, w in rows]
    cy = [c*rho*w+2*w for _, w in rows]
    da = [da0 if w == -1 else da1 for _, w in rows]
    dc = [dc0 if w == -1 else dc1 for _, w in rows]
    b = sum(p*(z-u)*(v-t) for p, z, u, v, t in zip(probs, f, af, y, cy))
    bhat = sum(p*(z-u-d)*(v-t-e) for p,z,u,d,v,t,e in zip(probs,f,af,da,y,cy,dc))
    assert bhat-b == sum(p*d*e for p,d,e in zip(probs,da,dc)); checks += 1
# Functional error versus cardinal error counterexample.
m = (F(1), F(0)); q1 = (F(0), F(1)); q2 = (F(9, 10), F(0))
assert dot(sub(m,q2),sub(m,q2)) == F(1,100) < dot(sub(m,q1),sub(m,q1)) == 2; checks += 1
assert abs(dot(q1,q1)-dot(m,m)) == 0 < abs(dot(q2,q2)-dot(m,m)) == F(19,100); checks += 1
print('geometry_cases', cases, 'checks', checks)

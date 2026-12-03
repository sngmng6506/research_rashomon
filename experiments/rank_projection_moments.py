from fractions import Fraction as F
from itertools import product


def contrast(p, cells, m):
    def energy(axis):
        return sum(sum(p[i]*m[i] for i,c in enumerate(cells) if c[axis]==a)**2 /
                   sum(p[i] for i,c in enumerate(cells) if c[axis]==a)
                   for a in set(c[axis] for c in cells))
    return energy(0)-energy(1)


def matrix(p, cells):
    masses = [{a:sum(p[i] for i,c in enumerate(cells) if c[k]==a)
               for a in set(c[k] for c in cells)} for k in (0,1)]
    return [[p[i]*p[j]*(F(c[0]==d[0],masses[0][c[0]])-F(c[1]==d[1],masses[1][c[1]]))
             for j,d in enumerate(cells)] for i,c in enumerate(cells)]


def quad(A,x):
    return sum(A[i][j]*x[i]*x[j] for i in range(len(x)) for j in range(len(x)))


def trace_product(A,S):
    return sum(A[i][j]*S[j][i] for i in range(len(A)) for j in range(len(A)))


checks = 0
cells = list(product((1,-1), repeat=2))
for r in map(F, ('-3/4','-1/2','0','1/2','3/4')):
    p = [(1+r*x*y)/4 for x,y in cells]
    for A,B,C,D in product(range(-2,3), repeat=4):
        m = [A+B*x+C*y+D*x*y for x,y in cells]
        assert contrast(p,cells,m)==(1-r*r)*(B*B-C*C)
        assert contrast(p,cells,m)==(sum(p[i]*m[i]*c[0] for i,c in enumerate(cells))**2-
                                     sum(p[i]*m[i]*c[1] for i,c in enumerate(cells))**2)
        checks += 2
    for s in product(range(3), repeat=4):
        mu = (3,1,-1,-3)
        d = contrast(p,cells,mu)
        rho = (1-r*r)*F((s[0]+s[3])*(s[1]+s[2]),4)
        for k in (-1,1):
            h = (s[0],k*s[1],-k*s[2],-s[3])
            val = sum(contrast(p,cells,[a+sgn*b for a,b in zip(mu,h)]) for sgn in (-1,1))/2
            assert val == d+k*rho
            checks += 1

cells = list(product(range(3),range(2)))
for weights in [(1,1,1,1,1,1),(1,2,3,4,5,6),(6,1,2,3,1,5)]:
    p = [F(w,sum(weights)) for w in weights]
    A = matrix(p,cells)
    for m in product(range(-1,2),repeat=6):
        assert contrast(p,cells,m)==quad(A,m)
        assert abs(quad(A,m))<=sum(w*x*x for w,x in zip(p,m))
        checks += 2
    for h in product(range(-1,2),repeat=6):
        mu = (1,2,3,4,5,6)
        S = [[x*y for y in h] for x in h]
        val = sum(contrast(p,cells,[a+sgn*b for a,b in zip(mu,h)]) for sgn in (-1,1))/2
        assert val==contrast(p,cells,mu)+trace_product(A,S)
        checks += 1

# A rank-two covariance beats all rank-one covariances with the same SD caps.
# Active cells share column 0; their regular-simplex Gram matrix has zero row sums.
p = [F(1,6)]*6
A = matrix(p,cells)
active = [0,2,4]
S = [[F(0) for _ in cells] for _ in cells]
for i in active:
    for j in active:
        S[i][j] = F(1) if i==j else F(-1,2)
assert trace_product(A,S)==F(1,4)
assert all(sum(row)==0 for row in S)
assert max(quad(A,[dict(zip(active,h)).get(i,0) for i in range(6)])
           for h in product((-1,1),repeat=3))==F(7,36)
# q=(3 trace(S_active)-1' S_active 1*2)/36 <= 1/4 for every feasible S.
checks += 3
print(f'RR6 checks={checks}; rank2 upper=1/4; rank1 upper=7/36')

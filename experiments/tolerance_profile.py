"""Deterministic finite-class identities, not empirical ML evidence."""
from fractions import Fraction as F
from itertools import product
import random


def gaps(loss):
    return [x-min(loss) for x in loss]


def width(g, phi, t):
    v = [p for e,p in zip(g,phi) if e <= t]
    return max(v)-min(v) if v else 0


def threshold(g, phi, s):
    return min(max(g[i],g[j]) for i,j in product(range(len(g)),repeat=2)
               if abs(phi[i]-phi[j]) >= s)


rng = random.Random(20261130)
for _ in range(200):
    n = rng.randrange(2,9)
    phi = [rng.randrange(-5,6) for _ in range(n)]
    l = [rng.randrange(0,20) for _ in range(n)]
    r = [x+rng.randrange(-4,5) for x in l]
    a,b = gaps(l),gaps(r)
    d = max(abs(x-y) for x,y in zip(a,b))
    D = max(phi)-min(phi)
    points = sorted(set(a+b))
    area = sum((y-x)*abs(width(a,phi,x)-width(b,phi,x))
               for x,y in zip(points,points[1:]))
    assert area <= d*D
    for s in range(1,D+1):
        ta,tb = threshold(a,phi,s),threshold(b,phi,s)
        assert abs(ta-tb) <= d
        for t in points:
            assert (width(a,phi,t)>=s)==(ta<=t)
            assert width(a,phi,t-d)<=width(b,phi,t)<=width(a,phi,t+d)

for eps in (F(1,10),F(1,2),F(9,10)):
    q0=(1+eps)/2
    h=(1-q0)/100
    for q in (q0-h,q0,q0+h):
        # X1,X2 independent Rademacher; Y=X1 with probability q else X2.
        def loss(a,b):
            return sum((q*(x-a*x-b*y)**2+(1-q)*(y-a*x-b*y)**2)/4
                       for x,y in product((-1,1),repeat=2))
        assert loss(q,0)==1-q*q
        assert loss(0,1-q)==1-(1-q)**2
        assert (loss(0,1-q)-loss(q,0)<=eps)==(q<=q0)
print('PASS: 200 finite-class profiles; 9 exact sparse regression boundary cases')

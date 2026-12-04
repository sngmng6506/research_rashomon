from fractions import Fraction as F
from itertools import product


def risk_removed(rows, omit):
    sums, counts = {}, {}
    for x, y in rows:
        key = tuple(v for i, v in enumerate(x) if i != omit)
        sums[key] = sums.get(key, 0) + y
        counts[key] = counts.get(key, 0) + 1
    return sum((y-F(sums[tuple(v for i,v in enumerate(x) if i!=omit)],
                         counts[tuple(v for i,v in enumerate(x) if i!=omit)]))**2
               for x,y in rows)/len(rows)


checks = cases = 0
for a,b in product((-2,-1,1,2), repeat=2):
    for h in product((-2,0,2), repeat=3):
        rows = [((x1,x2,w),a*x1+b*x2+h[w]*x1*x2)
                for x1,x2,w in product((-1,1),(-1,1),range(3))]
        H = sum(F(v*v,3) for v in h)
        hbar = F(sum(h),3)
        J = tuple(risk_removed(rows,j) for j in range(3))
        assert J == (a*a+H,b*b+H,H-hbar*hbar); checks += 1
        assert sum(y*x[0] for x,y in rows)==len(rows)*a; checks += 1
        assert sum(y*x[1] for x,y in rows)==len(rows)*b; checks += 1
        assert J[0]-J[1]==a*a-b*b; checks += 1
        assert min(J[:2])>J[2]; checks += 1
        cases += 1
# Under the random-sign prior, residual signs agree within each bin.
# Null residual signs are iid fair. Conditional TV is 1-2^(k-n).
tv_cases = 0
for M,n in product(range(1,6),range(1,6)):
    tv = F(0)
    collision = F(0)
    for w in product(range(M),repeat=n):
        k=len(set(w))
        mass=F(1,M**n)
        tv += mass*(1-F(1,2**(n-k)))
        collision += mass*(k<n)
        # Calculate TV directly by enumerating all residual signs.
        direct=F(0)
        for s in product((-1,1),repeat=n):
            consistent=all(s[i]==s[j] for i in range(n) for j in range(i) if w[i]==w[j])
            direct+=abs((F(1,2**k) if consistent else 0)-F(1,2**n))/2
        assert direct==1-F(1,2**(n-k)); checks+=1
        tv_cases+=1
    assert tv<=collision<=min(F(1),F(n*(n-1),2*M)); checks+=1
print('regression cases',cases,'bin sequence cases',tv_cases,'checks',checks)

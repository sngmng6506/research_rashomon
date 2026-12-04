from collections import Counter
from itertools import product
from math import log2, isclose

def H(rows, key):
    counts=Counter(key(r) for r in rows); n=len(rows)
    return -sum((c/n)*log2(c/n) for c in counts.values())

def hc(rows, y, w): return H(rows,lambda r:(y(r),w(r)))-H(rows,w)
def mi(rows,y,z,w): return hc(rows,y,w)-hc(rows,y,lambda r:(z(r),w(r)))
rows=list(product(range(2),range(2),range(3)))
Y=lambda r:r
X=[lambda r:(r[0],r[1]),lambda r:r[2]]
Z=[lambda r:(r[0],r[2]),lambda r:(r[1],r[2])]
checks=0
for k in [(),(0,),(1,),(0,1)]:
    z=lambda r:tuple(Z[i](r) for i in k)
    gap=hc(rows,Y,z)-hc(rows,Y,lambda r:r)
    vals=[]
    for j in range(2):
        w=X[1-j]; target=mi(rows,Y,X[j],w); c=mi(rows,Y,z,w)
        lost=mi(rows,Y,X[j],lambda r:(z(r),w(r)))
        assert isclose(c+lost,target,abs_tol=1e-12);checks+=1
        assert -1e-12<=lost<=gap+1e-12;checks+=1
        vals.append(c)
    expected=[len(k),log2(3) if k else 0]
    assert all(isclose(v,e,abs_tol=1e-12) for v,e in zip(vals,expected));checks+=1
    print(k, 'captured',vals,'global_gap',gap)
# XOR: violation of diminishing returns.
rows2=list(product(range(2),repeat=3)); y=lambda r:r[0]^r[1]; w=lambda r:r[2]
a=mi(rows2,y,lambda r:r[0],w);b=mi(rows2,y,lambda r:r[1],w);joint=mi(rows2,y,lambda r:(r[0],r[1]),w)
assert isclose(a,0,abs_tol=1e-12) and isclose(b,0,abs_tol=1e-12) and isclose(joint,1,abs_tol=1e-12);checks+=1
# Exact scalar leakage.
rows3=list(product(range(2),repeat=2))
from fractions import Fraction as F
for delta in [F(1),F(1,1000),F(1,10**9),F(0)]:
    c=mi(rows3,lambda r:r[0],lambda r:delta*r[0]+r[1],lambda r:r[1]); assert isclose(c,int(delta!=0),abs_tol=1e-12);checks+=1
# Log-loss transport for positive probability models.
for counts in [(3,1,1,3),(2,2,1,3),(1,3,3,1)]:
  for p0,p1 in product([F(1,5),F(1,2),F(4,5)],repeat=2):
    rows4=[(x,y) for (x,y),n in zip(product(range(2),repeat=2),counts) for _ in range(n)]
    p=[p0,p1]; q=sum(p[x] for x,y in rows4)/len(rows4)
    f=lambda x,y: p[x] if y else 1-p[x]
    r=lambda y:q if y else 1-q
    rf=-sum(log2(float(f(x,y))) for x,y in rows4)/len(rows4)
    rr=-sum(log2(float(r(y))) for x,y in rows4)/len(rows4)
    kfull=rf-hc(rows4,lambda r:r[1],lambda r:r[0]); kred=rr-H(rows4,lambda r:r[1]); target=mi(rows4,lambda r:r[1],lambda r:r[0],lambda r:0)
    assert isclose(rr-rf,target+kred-kfull,abs_tol=1e-12);checks+=1
    assert kfull+1e-12>=kred;checks+=1
print('checks',checks)

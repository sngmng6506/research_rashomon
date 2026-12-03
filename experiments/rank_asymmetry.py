from fractions import Fraction as F
from itertools import product

def importance(rows,j):
    groups={}
    for x,y in rows:
        k=x[:j]+x[j+1:]
        groups.setdefault(k,[]).append(y)
    return sum(sum((y-F(sum(v),len(v)))**2 for y in v) for v in groups.values())/len(rows)

def moments(v):
    mu=F(sum(v),len(v))
    return mu,sum((x-mu)**2 for x in v)/len(v)

checks=cases=0
seq=list(product((-1,0,1),repeat=2))
for A,B,C,D in product(seq,repeat=4):
    rows=[((x,y,w),A[w]+B[w]*x+C[w]*y+D[w]*x*y) for x,y,w in product((-1,1),(-1,1),range(2))]
    a,vb=moments(B); b,vc=moments(C)
    J1,J2=[importance(rows,j) for j in (0,1)]
    assert J1-J2==a*a-b*b+vb-vc; checks+=1
    assert sum(z*x[0] for x,z in rows)/len(rows)==a; checks+=1
    assert sum(z*x[1] for x,z in rows)/len(rows)==b; checks+=1
    d=a*a-b*b
    if abs(d)>abs(vb-vc):
        assert d*(J1-J2)>0; checks+=1
    cases+=1
# Two indistinguishable mixture families in the absence of block collisions.
# W consists of a block index and a fair within-block side; h=t*eta[block]*side.
# Residual multipliers 1, x1*x2, x1, x2 are all signs.
# For fixed observed X, the no-collision conditional distribution is uniform.
# Enumerate exact TV on small sequences for two contrasting multipliers.
tv_cases=0
for M,n in product(range(1,4),range(1,5)):
    signs=list(product((-1,1),repeat=M))
    for blocks in product(range(M),repeat=n):
        k=len(set(blocks))
        p={}
        for eta in signs:
            z=tuple(eta[b] for b in blocks)
            p[z]=p.get(z,0)+F(1,len(signs))
        for mask in product((-1,1),repeat=n):
            q={tuple(a*b for a,b in zip(z,mask)):v for z,v in p.items()}
            tv=sum(abs(p.get(z,0)-q.get(z,0)) for z in p.keys()|q.keys())/2
            assert tv<=int(k<n); checks+=1; tv_cases+=1
# Exact score separation, same zero noise, even same full strict order.
for t in (F(1,4),F(1,2)):
    A=[-t,t]; a,b=F(2),F(1)
    for interaction in (False,True):
        rows=[((x,y,w),a*x+b*y+A[w]*(x*y if interaction else 1)) for x,y,w in product((-1,1),(-1,1),range(2))]
        J=tuple(importance(rows,j) for j in range(3))
        assert J==(a*a+interaction*t*t,b*b+interaction*t*t,t*t); checks+=1
        assert J[0]>J[1]>J[2];checks+=1
# Sharp reversal above leakage threshold, same means and zero noise.
for t in (F(1),F(2)):
    for feature in (0,1):
        rows=[((x,y,w),2*x+y+t*(2*w-1)*(x if feature==0 else y)) for x,y,w in product((-1,1),(-1,1),range(2))]
        assert importance(rows,0)-importance(rows,1)==3+(1 if feature==0 else -1)*t*t; checks+=1
print('regression cases',cases,'mixture checks',tv_cases,'total checks',checks)

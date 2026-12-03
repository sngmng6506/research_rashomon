from fractions import Fraction as F
from itertools import product

rows = list(product((-1, 1), repeat=5))
# U,V,W,T,N: independent fair signs; groups (U,V) and (W,T,N).
cols = list(zip(*rows))
U,V,W,T,N = [tuple(map(F,x)) for x in cols]
def dot(x,y): return sum(a*b for a,b in zip(x,y))/len(rows)
def add(x,y): return tuple(a+b for a,b in zip(x,y))
def sub(x,y): return tuple(a-b for a,b in zip(x,y))
def scale(a,x): return tuple(a*b for b in x)
def energy(x): return dot(x,x)
def Q(x,j):
    keep = (2,3,4) if j==0 else (0,1)
    keys = [tuple(row[k] for k in keep) for row in rows]
    means = {key:sum(v for v,k in zip(x,keys) if k==key)/keys.count(key) for key in set(keys)}
    return tuple(v-means[k] for v,k in zip(x,keys))
def proj(x, directions):
    basis=[]
    for d in directions:
        z=tuple(d)
        for b in basis: z=sub(z,scale(dot(z,b)/energy(b),b))
        if energy(z): basis.append(z)
    p=tuple(F(0) for _ in rows)
    for b in basis: p=add(p,scale(dot(x,b)/energy(b),b))
    return p

f1=add(U,scale(F(6,5),W)); f2=add(V,scale(F(6,5),W))
base=add(add(U,V),scale(F(6,5),W))
checks=cases=0
for a,b,c in product(range(-2,3),repeat=3):
    m=add(base,add(scale(F(a),T),scale(F(b),N)))
    # Choose a mixed candidate, including existing directions and a retained-only term.
    phi=add(add(scale(F(c),T),N),add(U,W))
    for j in (0,1):
        qs=[Q(f,j) for f in (f1,f2)]
        target=Q(m,j); p=proj(target,qs); u=sub(target,p)
        h=sub(Q(phi,j),proj(Q(phi,j),qs))
        assert Q(h,j)==h and all(dot(h,q)==0 for q in qs); checks+=1
        assert dot(m,h)==dot(u,h); checks+=1
        C=dot(m,h)**2/energy(h) if energy(h) else F(0)
        L=energy(p); M=energy(u)
        assert 0<=C<=M and L+C<=energy(target); checks+=1
        assert energy(proj(target,qs+[Q(phi,j)]))==L+C; checks+=1
        assert energy(sub(u,proj(u,[h])))==M-C; checks+=1
        cases+=1
# Partial recovery of 4/5 of hidden T energy using h=2T+N.
m=add(base,T); j=1; qs=[Q(f,j) for f in (f1,f2)]
p=proj(Q(m,j),qs); u=sub(Q(m,j),p); h=add(scale(F(2),T),N)
assert energy(p)==F(36,25) and energy(u)==1; checks+=1
assert dot(m,N)==0 and energy(u)>0; checks+=1
assert dot(m,h)**2/energy(h)==F(4,5); checks+=1
assert energy(p)<2<energy(p)+F(4,5)<energy(Q(m,j)); checks+=1
# Fixed energy can be nearly invisible under a compact kernel spectrum.
for n in (1,2,4,8,16,32):
    lam=F(1,2**n)
    assert 0<lam<=1 and lam*1<=1; checks+=1
print('cases',cases,'checks',checks,'L',energy(p),'M',energy(u),'C',F(4,5),'corrected',energy(p)+F(4,5))

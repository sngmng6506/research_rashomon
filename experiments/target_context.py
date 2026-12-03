from fractions import Fraction as F
from itertools import product, combinations

rows=list(product((-1,1),repeat=3))
subsets=[s for k in range(4) for s in combinations(range(3),k)]

def values(f,p):
    mu=sum(w*y for w,y in zip(p,f))
    out={}
    for s in subsets:
        mass={}; moment={}
        for x,w,y in zip(rows,p,f):
            key=tuple(x[i] for i in s)
            mass[key]=mass.get(key,0)+w
            moment[key]=moment.get(key,0)+w*y
        out[s]=sum(moment[k]**2/w for k,w in mass.items() if w)-mu**2
    return out

def add(s,i): return tuple(sorted((*s,i)))

checks=cases=0
# product, correlated full support, and duplicate-coordinate designs
laws=[[F(1,8) for x in rows],
      [(1+F(1,2)*x[0]*x[2])/8 for x in rows],
      [(1+x[0]*x[2])*F(1,8) for x in rows]]
for p in laws:
    for coef in product((-1,0,1),repeat=7):
        f=[sum(a*__import__('math').prod(x[i] for i in s) for a,s in zip(coef,subsets[1:])) for x in rows]
        v=values(f,p)
        for i,j in combinations(range(3),2):
            w=tuple(k for k in range(3) if k not in (i,j))
            ji=v[(0,1,2)]-v[add(w,j)]
            jj=v[(0,1,2)]-v[add(w,i)]
            assert ji-jj==v[add(w,i)]-v[add(w,j)]; checks+=1
            mi,mj=v[(i,)],v[(j,)]
            ci=v[add(w,i)]-v[w]-mi
            cj=v[add(w,j)]-v[w]-mj
            assert ji-jj==mi-mj+ci-cj; checks+=1
            # two-variable subgame: adding the other is the only context
            both=tuple(sorted((i,j)))
            assert (v[both]-mj)-(v[both]-mi)==mi-mj; checks+=1
        cases+=1
# Interaction-only source of reversal with independent inputs.
f=[2*x+y+2*y*z for x,y,z in rows]; v=values(f,laws[0])
assert (v[(0,)],v[(1,)])==(4,1); checks+=1
assert (v[(0,1,2)]-v[(1,2)],v[(0,1,2)]-v[(0,2)])==(4,5); checks+=1
# Redundancy-only source of reversal in an additive model.
f=[2*x+y for x,y,z in rows]; v=values(f,laws[2])
assert (v[(0,)],v[(1,)])==(4,1); checks+=1
assert (v[(0,1,2)]-v[(1,2)],v[(0,1,2)]-v[(0,2)])==(0,1); checks+=1
print('cases',cases,'checks',checks)

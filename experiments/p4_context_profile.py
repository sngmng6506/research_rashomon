from fractions import Fraction as F
from itertools import combinations, product
from math import comb

# Independent fair-sign ANOVA terms, specified by nonnegative energies.
def profiles(d, v):
    def value(s):
        return sum(w for a,w in v.items() if a <= s)
    return tuple(tuple(sum((value(frozenset(s)|{j})-value(frozenset(s))
                            for s in combinations([i for i in range(d) if i!=j], k)), F(0))/comb(d-1,k)
                       for k in range(d)) for j in range(d))

def formula(d,v,j,k):
    return sum((F(w*comb(k,len(a)-1),comb(d-1,len(a)-1))
                for a,w in v.items() if j in a and len(a)-1<=k),F(0))

def report(p):
    return tuple((r[0],sum(r)/len(r),r[-1]) for r in p)

checks=0
for vals in product(range(3),repeat=7):
    sets=[frozenset(a) for k in range(1,4) for a in combinations(range(3),k)]
    v=dict(zip(sets,vals)); p=profiles(3,v)
    assert all(p[j][k]==formula(3,v,j,k) for j in range(3) for k in range(3));checks+=1
    assert sum(r[1] for r in report(p))==sum(vals);checks+=1
    assert all(r[0]<=r[1]<=r[2] for r in report(p));checks+=1
v={frozenset({0}):2,frozenset({1,2}):3}
p=profiles(3,v)
assert p[0]==(2,2,2) and p[1]==(0,F(3,2),3);checks+=1
assert report(p)[0][1]>report(p)[1][1] and p[0][-1]<p[1][-1];checks+=1
# Two games with identical reports for every feature but opposing intermediate order.
v={frozenset({0,2}):1,frozenset({0,2,3,4}):2,frozenset({1,2,3}):3}
w={frozenset(1-i if i in (0,1) else i for i in a):x for a,x in v.items()}
p,q=profiles(5,v),profiles(5,w)
assert report(p)==report(q);checks+=1
assert tuple(a-b for a,b in zip(p[0],p[1]))==(0,F(1,4),0,F(-1,4),0);checks+=1
assert tuple(a-b for a,b in zip(q[0],q[1]))==(0,F(-1,4),0,F(1,4),0);checks+=1
print('checks',checks,'games',3**7,'identical reports',report(p),'pair profiles',p[0],p[1])

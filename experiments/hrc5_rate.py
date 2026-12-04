from itertools import permutations, product
from collections import Counter
from math import log2, factorial, isclose
from fractions import Fraction as F

# Ranks are strict orderings. Inversion distribution via insertion digits.
def inv(p):
    return sum(x>y for i,x in enumerate(p) for y in p[i+1:])
def counts(d):
    a=[1]
    for j in range(1,d+1):
        b=[0]*(len(a)+j-1)
        for k,v in enumerate(a):
            for l in range(j): b[k+l]+=v
        a=b
    return a

def mallows(d,q):
    a=counts(d); weights=[F(c)*q**k for k,c in enumerate(a)]; z=sum(weights)
    mean=sum(k*w for k,w in enumerate(weights))/z
    h=log2(float(z))-float(mean)*log2(float(q)) if q else 0.
    return z,mean,h

checks=0
for d in range(2,8):
    a=counts(d); ps=list(permutations(range(d))); empirical=Counter(inv(p) for p in ps)
    assert a==[empirical[k] for k in range(len(a))]; checks+=1
    assert sum(a)==factorial(d) and a==a[::-1]; checks+=1
    for q in [F(1,10),F(1,4),F(1,2),F(3,4),F(1)]:
        z,m,h=mallows(d,q); z2=sum(q**inv(p) for p in ps)
        assert z==z2;checks+=1
        assert m==sum(inv(p)*q**inv(p) for p in ps)/z2;checks+=1
        assert isclose(h,-sum(float(q**inv(p)/z2)*log2(float(q**inv(p)/z2)) for p in ps),abs_tol=1e-10);checks+=1
        assert 0<=h<=log2(factorial(d))+1e-10;checks+=1
# Uniform source/reproduction construction with independent Mallows error.
for d in range(2,5):
    ps=list(permutations(range(d)))
    for q in [F(1,4),F(1,2),F(1)]:
        z,m,h=mallows(d,q); joint=Counter()
        for hat,e in product(ps,repeat=2):
            pi=tuple(hat[k] for k in e); joint[pi,hat]+=q**inv(e)/(z*len(ps))
        assert all(sum(joint[p,r] for r in ps)==F(1,len(ps)) for p in ps);checks+=1
        assert all(sum(joint[p,r] for p in ps)==F(1,len(ps)) for r in ps);checks+=1
        distortion=sum(prob*inv(tuple(r.index(k) for k in p)) for (p,r),prob in joint.items())
        assert distortion==m;checks+=1
        mutual=sum(float(v)*log2(float(v*len(ps)**2)) for v in joint.values())
        assert isclose(mutual,log2(len(ps))-h,abs_tol=1e-10);checks+=1
# Explicit report anchor: uniform report, true permutation = report composed with Mallows error.
# Conditional entropy is an exact zero-distortion cost only if encoder sees true rank.
for q in [F(1,4),F(1,2),F(3,4),F(1)]:
    _,m,h=mallows(6,q); print('d=6 q',str(q),'E_inversions',float(m),'conditional_entropy_bits',h,'saving_bits',log2(factorial(6))-h)
print('checks',checks)

from fractions import Fraction as F
from itertools import product

# Exact coefficient snapshot experiment, not trained models.
def dot(x,y): return sum(a*b for a,b in zip(x,y))
def bounds(b, gamma):
    a=tuple(max(abs(row[j]) for row in b) for j in range(len(gamma)))
    return a,tuple(x/g for x,g in zip(a,gamma))
def contrast_bounds(c,L,U):
    lo=sum(w*(l if w>=0 else u)**2 for w,l,u in zip(c,L,U))
    hi=sum(w*(u if w>=0 else l)**2 for w,l,u in zip(c,L,U))
    return lo,hi

def gains(b,t):
    return tuple(tuple(x/y if y else F(0) for x,y in zip(row,t)) for row in b)

checks=cases=0
for a in product(range(1,4),repeat=3):
    for gamma in product([F(1),F(1,2),F(1,4)],repeat=3):
        b=(tuple(F(x) for x in a),tuple(F(x,2) for x in a))
        L,U=bounds(b,gamma)
        for c in [(1,1,-1),(1,-1,0),(0,-1,1)]:
            lo,hi=contrast_bounds(c,L,U)
            vals=[]
            for t in product(*[(l,(l+u)/2,u) for l,u in zip(L,U)]):
                s=gains(b,t)
                assert all(0<=x<=1 for row in s for x in row); checks+=1
                assert all(max(row[j] for row in s)>=gamma[j] for j in range(3)); checks+=1
                assert tuple(tuple(x*y for x,y in zip(row,t)) for row in s)==b; checks+=1
                vals.append(dot(c,[x*x for x in t]))
            assert min(vals)==lo and max(vals)==hi; checks+=1
            cases+=1
# Complementary capture example: both raw reports prefer feature 2.
b=((F(1),F(1,2),F(6,5)),(F(1,2),F(1),F(6,5)))
r=tuple((row[0]**2+row[1]**2,row[2]**2) for row in b)
assert r==((F(5,4),F(36,25)),)*2;checks+=1
L,U=bounds(b,(F(9,10),)*3)
lo,hi=contrast_bounds((1,1,-1),L,U)
assert lo==F(2,9) and hi==F(200,81)-F(36,25);checks+=1
for t,sign in [((F(1),F(1),F(6,5)),1),((F(1),F(1),F(2)),-1)]:
    s=gains(b,t)
    assert all(0<=x<=1 for row in s for x in row);checks+=1
    assert tuple(tuple(x*y for x,y in zip(row,t)) for row in s)==b;checks+=1
    assert sign*(t[0]**2+t[1]**2-t[2]**2)>0;checks+=1
# Orthogonal common-sample model: unknown gains estimated against W recover W, not theta.
for w in product(range(-2,3),repeat=3):
    s=(F(1,2),F(3,4),F(1))
    z=tuple(x*y for x,y in zip(w,s))
    for k in range(3):
        if w[k]:
            shat=z[k]/w[k]
            assert shat==s[k] and z[k]**2/shat**2==w[k]**2;checks+=1
        else:
            assert z[k]==0;checks+=1
# All zero column with strictly positive coverage forces zero amplitude.
assert bounds(((F(0),),(F(0),)),(F(1,2),))==((F(0),),(F(0),));checks+=1
print('cases',cases,'checks',checks,'reports',r,'contrast interval',lo,hi)

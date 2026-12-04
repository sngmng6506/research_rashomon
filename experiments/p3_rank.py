from fractions import Fraction as F
from itertools import product

# Independent fair binary X1, X2; orthonormal basis X1,X2,X1*X2.
# Frozen f = a X1 + b X2 + c X1 X2. Q1, Q2 are diagonal in this basis.
def dot(x,y): return sum(a*b for a,b in zip(x,y))
def sub(x,y): return tuple(a-b for a,b in zip(x,y))
def scale(a,x): return tuple(a*b for b in x)
def project(x,d):
    return scale(dot(x,d)/dot(d,d),d) if dot(d,d) else (F(0),)*len(x)
def norm2(x): return dot(x,x)
def Q(x,j): return (x[0],F(0),x[2]) if j==0 else (F(0),x[1],x[2])
checks=cases=0
example=None
for a,b,c in product(range(1,5),range(1,5),range(0,4)):
    f=tuple(map(F,(a,b,c)))
    ds=((F(c),F(0),F(-a)),(F(0),F(c),F(-b)))
    # Exact squared spectral norm of difference of rank-one orthogonal projectors.
    gap2=1-dot(*ds)**2/(norm2(ds[0])*norm2(ds[1]))
    for m0 in product(range(-3,4),repeat=3):
        m=tuple(map(F,m0)); e=sub(m,f); B=norm2(e)
        L=[norm2(project(Q(m,j),Q(f,j))) for j in (0,1)]
        R=[norm2(project(e,ds[j])) for j in (0,1)]
        J=[norm2(Q(m,j)) for j in (0,1)]
        assert all(dot(ds[j],Q(f,j))==0 and Q(ds[j],j)==ds[j] for j in (0,1)); checks+=1
        assert all(J[j]==L[j]+R[j] for j in (0,1));checks+=1
        assert all(0<=r<=B for r in R); checks+=1
        diff=R[0]-R[1];d=L[0]-L[1]
        assert diff**2<=gap2*B**2; checks+=1
        if d*d>gap2*B**2:
            assert d*(J[0]-J[1])>0; checks+=1
        if c>0 and gap2>0 and d and d*d>gap2*B**2 and abs(d)<=B and example is None:
            example=(f,m,tuple(L),tuple(R),tuple(J),B,gap2,d)
        cases+=1
# Cancellation example, arbitrarily large missing interaction.
for t in range(-50,51):
    f=(F(1),F(1),F(0));m=(F(2),F(1),F(t))
    J=[norm2(Q(m,j)) for j in (0,1)]
    L=[norm2(project(Q(m,j),Q(f,j))) for j in (0,1)]
    assert J[0]-J[1]==L[0]-L[1]==3;checks+=1
assert example is not None;checks+=1
print('cases',cases,'checks',checks)
print('nonzero gap example',example)

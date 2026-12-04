from fractions import Fraction as F
from itertools import product

def dot(x,y): return sum(a*b for a,b in zip(x,y))
def mv(A,x): return tuple(dot(row,x) for row in A)
# A uses known squared response factors for orthogonal components.
A=((F(1),F(1,4),F(0)),(F(0),F(0),F(1)),(F(1,4),F(1),F(0)),(F(0),F(0),F(1)))
c=(1,1,-1); w=(F(4,5),F(-1,2),F(4,5),F(-1,2))
checks=0
assert tuple(dot(w,col) for col in zip(*A))==c;checks+=1
v=(F(3,2),F(3,2),F(2)); r=mv(A,v)
assert r==(F(15,8),F(2),F(15,8),F(2));checks+=1
assert dot(w,r)==1;checks+=1
# Identical rank reports with different truth when a mixed-sign contrast is not in row space.
A0=((F(1),F(1,4),F(0)),(F(0),F(0),F(1)))
v1=(F(1,2),F(2),F(2));v2=(F(3,4),F(1),F(2))
assert mv(A0,v1)==mv(A0,v2);checks+=1
assert dot(c,v1)>0>dot(c,v2);checks+=1
# Independent noise with Gaussian second/fourth moments: P(-1,0,+1)=(1,4,1)/6.
# Shared noisy coefficients for ALL learners; exact rational mean and covariance.
atoms=list(product([-1,0,1],repeat=3)); probs=[F(4**sum(e==0 for e in z),216) for z in atoms]
s2=F(1,3)
assert sum(probs)==1;checks+=1
for theta in product(range(-2,3),repeat=3):
    v=tuple(t*t for t in theta); raw=[]
    for z in atoms:
        obs=tuple((t+e)**2 for t,e in zip(theta,z));raw.append(mv(A,obs))
    means=tuple(sum(p*r[j] for p,r in zip(probs,raw)) for j in range(4))
    assert means==mv(A,tuple(t+s2 for t in v));checks+=1
    cov=tuple(tuple(sum(p*(r[i]-means[i])*(r[j]-means[j]) for p,r in zip(probs,raw)) for j in range(4)) for i in range(4))
    V=tuple(4*s2*t+2*s2*s2 for t in v)
    assert cov==tuple(tuple(sum(A[i][k]*A[j][k]*V[k] for k in range(3)) for j in range(4)) for i in range(4));checks+=1
    corr=[dot(w,r)-s2*sum(c) for r in raw]
    assert sum(p*t for p,t in zip(probs,corr))==dot(c,v);checks+=1
    assert sum(p*(t-dot(c,v))**2 for p,t in zip(probs,corr))==sum(c[k]**2*V[k] for k in range(3));checks+=1
    assert all(t==dot(c,tuple((b+e)**2-s2 for b,e in zip(theta,z))) for t,z in zip(corr,atoms));checks+=1
    assert cov[1]==cov[3];checks+=1
print('checks',checks,'fixture reports',mv(A,(F(3,2),F(3,2),F(2))),'contrast',1)

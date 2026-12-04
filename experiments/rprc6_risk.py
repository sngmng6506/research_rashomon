from fractions import Fraction as F
from itertools import product
from math import comb, log, sqrt


def dot(a,b): return sum(x*y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def norm2(a): return dot(a,a)
def loss(y,f): return (y-f)**2

count=0
# Pointwise ensemble identity, including nonuniform and zero weights.
for y,f1,f2,f3,w in product(range(-2,3),range(-2,3),range(-2,3),range(-2,3),[(F(1),F(0),F(0)),(F(1,3),)*3,(F(1,2),F(1,3),F(1,6))]):
    fs=(f1,f2,f3); g=dot(w,fs); A=sum(z*(f-g)**2 for z,f in zip(w,fs))
    assert sum(z*loss(y,f) for z,f in zip(w,fs))==loss(y,g)+A;count+=1
# Orthogonal fixed-design aggregate risk differences exactly recover projections.
centers=[(F(2,5),F(1,2)),(F(4,5),F(1,2)),(F(2,5),F(3,4))]
for x,y,W in product(range(-4,5),range(-4,5),[F(0),F(1,5),F(1)]):
    z=(F(x,4),F(y,4)); rs=[W+norm2(sub(z,f)) for f in centers]
    for j in [1,2]:
        d=sub(centers[j],centers[0]); p=(norm2(centers[j])-norm2(centers[0])-(rs[j]-rs[0]))/2
        assert p==dot(z,d);count+=1
    assert (p/(F(1,4)))==z[1];count+=1
    p=(norm2(centers[1])-norm2(centers[0])-(rs[1]-rs[0]))/2
    assert p/F(2,5)==z[0];count+=1
    # Reflect z across affine hull of first two centers, hold W fixed.
    zr=(z[0],1-z[1]);assert rs[:2]==[W+norm2(sub(zr,f)) for f in centers[:2]];count+=1
m1=(F(3,5),F(1,10));m2=(F(3,5),F(9,10))
for f in centers[:2]:
    assert norm2(sub(m1,f))==norm2(sub(m2,f))==F(1,5);count+=1
assert m1[0]**2-m1[1]**2==F(7,20);count+=1
assert m2[0]**2-m2[1]**2==-F(9,20);count+=1
# Known-design bounded noiseless fixture: X1,X2 independent fair signs.
# g=(X1+X2)/2, m=(X1+X2)/3+(X1-X2)/6.
# |Y|<=1, |g|<=1; direct score Y*(X1+X2)/2 in [-1,1].
for x1,x2 in product([-1,1],repeat=2):
    g=F(x1+x2,2);Y=F(x1+x2,3)+F(x1-x2,6);z=Y*F(x1+x2,2)
    assert abs(Y)<=1 and abs(g)<=1 and (Y-g)**2==F(1,9);count+=1
    assert z== (F(2,3) if x1==x2 else 0);count+=1
alpha=.05
for n in [32,64,128,256,512]:
    h=sqrt(log(1/alpha)/(2*n))
    risk_cert=F(1,9)+4*h < .5
    direct_power=sum(comb(n,k) for k in range(n+1) if 2*k/(3*n)>2*h)/2**n
    print(n, risk_cert, f'{direct_power:.9f}', f'{float(F(1,9)+4*h):.6f}')
print('assertions',count)

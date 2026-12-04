from fractions import Fraction as F
from itertools import product
from math import erfc, sqrt

def dot(a,b): return sum(x*y for x,y in zip(a,b))
def solve2(s,d):
    a,b,c=s; det=a*c-b*b
    assert a>0 and det>0
    return ((c*d[0]-b*d[1])/det,(a*d[1]-b*d[0])/det)
def tail(q): return erfc(sqrt(float(q)/2))/2
count=cases=0
# Conditional Gaussian representation A|T~N(T*a,1), R|A,T~N(c*A+T*d,S).
# Verify block precision, Schur complement and gain relative to each single report.
for a,c1,c2,d1,d2,b in product([F(0),F(3,5),F(1)], [F(-1,2),F(0),F(1,2)], [F(-1,2),F(0),F(1,2)], [F(-1,2),F(0),F(1,2)], [F(-1,2),F(0),F(1,2)], [F(-1,2),F(0),F(1,2)]):
    s=(F(3,4),b,F(3,4)); c=(c1,c2); d=(d1,d2)
    w=solve2(s,d); w0=a-dot(c,w); mu=(a,d1+c1*a,d2+c2*a)
    sigma=((F(1),c1,c2),(c1,s[0]+c1*c1,b+c1*c2),(c2,b+c1*c2,s[2]+c2*c2))
    W=(w0,*w); q=a*a+dot(d,w)
    assert tuple(dot(row,W) for row in sigma)==mu;count+=1
    assert dot(mu,W)==q;count+=1
    assert q>=a*a+d1*d1/s[0] and q>=a*a+d2*d2/s[2];count+=1
    assert (q==a*a)==(d==(0,0));count+=1
    assert tail(q)<=tail(a*a)+1e-15;count+=1
    cases+=1
# Explicit heterogeneous score fixture.
a=F(3,5); c=(F(1,2),F(1,2)); d=(F(1,2),F(1,10)); S=(F(3,4),F(1,2),F(3,4));w=solve2(S,d);w0=a-dot(c,w);q=a*a+dot(d,w)
assert (w0,*w)==(F(9,25),F(26,25),F(-14,25));count+=1
assert q==F(103,125);count+=1
assert a*a+d[0]**2/S[0]==F(52,75);count+=1
print('cases',cases,'assertions',count,'weights',(w0,*w),'SNR',q)
print('data',tail(a*a),'best_single_with_data',tail(F(52,75)),'both',tail(q))

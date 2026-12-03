import numpy as np
from itertools import product
from fractions import Fraction as F

# Conditional mean energy for a categorical conditioning variable.
def stat(c, y):
    n=len(y)
    _,ix=np.unique(c,return_inverse=True)
    k=np.bincount(ix); s=np.bincount(ix,weights=y); t=np.bincount(ix,weights=y*y)
    ok=k>=2
    return np.sum((s[ok]**2-t[ok])/(k[ok]-1))/n, np.sum(k==1)/n


def interval(c,y,delta=.025,L=1):
    z,s=stat(c,y); n=len(y)
    r=L**2*(np.sqrt(8*np.log(4/delta)/n)+np.sqrt(np.log(4/delta)/(2*n)))
    return max(0,z-r),min(L**2,z+r+L**2*s),s

# Exact expectations conditional on cell assignments; bounded differences.
checks=0
for n in range(2,6):
    for c in product(range(2),repeat=n):
        mu=[F(1,3),F(-1,2)]
        target=sum(mu[c[i]]**2 for i in range(n) if c.count(c[i])>=2)/n
        zmean=F(0)
        for y in product((-1,1),repeat=n):
            pr=F(1)
            for i in range(n):pr*= (1+y[i]*mu[c[i]])/2
            z= sum(F(y[i]*y[j],n*(c.count(c[i])-1)) for i in range(n) for j in range(n) if i!=j and c[i]==c[j])
            zmean+=pr*z
            for i in range(n):
                change=F(-4*y[i]*sum(y[j] for j in range(n) if j!=i and c[j]==c[i]),n*(c.count(c[i])-1)) if c.count(c[i])>=2 else 0
                assert abs(change)<=F(4,n);checks+=1
        assert zmean==target;checks+=1
print('exact checks',checks)
# Dependent X1,X2; independent context W uniform, noisy binary outcome.
# E[Y|X1,X2,W]=.6 X1 + .2 X2 + .1*(-1)^W, bounded by .9.
# P(X1=X2)=.8, fair signs; exact Q(-2)-Q(-1)=(1-.6**2)*(.6**2-.2**2)=.2048.
rng=np.random.default_rng(61203); reps=400; truth=.2048
for M in (2,32,256):
    for n in (128,1024,8192):
        cover=cert=0; singles=[]; widths=[]
        for _ in range(reps):
            x=rng.choice([-1,1],n); z=x*np.where(rng.random(n)<.8,1,-1); w=rng.integers(M,size=n)
            m=.6*x+.2*z+.1*(1-2*(w%2)); y=np.where(rng.random(n)<(1+m)/2,1.,-1.)
            l1,u1,s1=interval(2*w+(x>0),y); l2,u2,s2=interval(2*w+(z>0),y)
            lo,hi=l1-u2,u1-l2
            cover+=lo<=truth<=hi; cert+=lo>0
            singles.append((s1+s2)/2);widths.append(hi-lo)
        print(M,n,cover,cert,round(np.mean(singles),5),round(np.mean(widths),5))

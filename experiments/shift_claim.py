"""Exact covariate-shift claim reversal check, not an empirical benchmark."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product

A=F(1,2)
models=(lambda x:x[0]+A*x[2],lambda x:x[1]+A*x[2],lambda x:x[1])


def law(p):
    return [((c+u,c-u,v,c+A*v),w/4)
            for c,w in ((-1,p/2),(0,1-p),(1,p/2))
            for u,v in product((-1,1),repeat=2)]


def check(p):
    rows=law(p)
    def loss(f,z): return (z[3]-f(z[:3]))**2
    risks=[sum(w*loss(f,z) for z,w in rows) for f in models]
    assert risks==[1,1,F(5,4)]
    joint=defaultdict(F)
    for z,w in rows:
        joint[tuple(loss(f,z) for f in models)]+=w
        assert z[3]==(z[0]+z[1])/2+A*z[2]
    assert dict(joint)=={(1,1,F(1,4)):F(1,2),(1,1,F(9,4)):F(1,2)}
    for f in models[:2]:
        group=sum(w*wp*loss(f,(zp[0],zp[1],z[2],z[3])) for z,w in rows for zp,wp in rows)-1
        third=sum(w*wp*loss(f,(z[0],z[1],zp[2],z[3])) for z,w in rows for zp,wp in rows)-1
        assert (group,third)==(2*p,F(1,2))
        assert group-third==2*(p-F(1,4))
    return dict(rows)


if __name__=='__main__':
    for k in range(3,15):
        h=F(1,2**k)
        low,high=check(F(1,4)-h),check(F(1,4)+h)
        assert low.keys()==high.keys()
        ratios=[high[z]/low[z] for z in low]
        assert min(ratios)==(F(3,4)-h)/(F(3,4)+h)
        assert max(ratios)==(F(1,4)+h)/(F(1,4)-h)
        assert sum(abs(low[z]-high[z]) for z in low)/2==2*h
    print('PASS: 12 pairs of covariate shifts; identical joint loss laws, reversed unanimous PFI ranking')

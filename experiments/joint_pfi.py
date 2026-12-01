"""Exact finite-support identities, not empirical model performance."""
from fractions import Fraction as Q
from itertools import product
from collections import defaultdict


def law(p):
    return [( (c+u,c-u,v,c+v), w/4)
            for c,w in ((-1,p/2),(0,1-p),(1,p/2))
            for u,v in product((-1,1),repeat=2) if w]


models = (lambda x:x[0]+x[2],lambda x:x[1]+x[2],lambda x:x[1])


def loss(f,z):
    return (z[3]-f(z[:3]))**2


def compute(p):
    data=law(p)
    risks=[sum(w*loss(f,z) for z,w in data) for f in models]
    joint=defaultdict(Q)
    for z,w in data:
        joint[tuple(loss(f,z) for f in models)]+=w
    phi=[]
    for i,f in enumerate(models):
        vals=[]
        for j in (0,2):
            switched=sum(w*wp*loss(f,z[:j]+(zp[j],)+z[j+1:])
                         for z,w in data for zp,wp in data)
            vals.append(switched-risks[i])
        phi.append(tuple(vals))
    distances={(i,j):max(abs(a-b) for a,b in zip(phi[i],phi[j]))
               for i in range(3) for j in range(i+1,3)}
    tau=min(max(risks[i],risks[j])-min(risks)
            for (i,j),d in distances.items() if d>=1)
    return risks,dict(joint),phi,tau


if __name__=='__main__':
    for i in range(1,100):
        p=Q(i,100)
        risks,joint,phi,tau=compute(p)
        assert risks==[1,1,2]
        assert joint=={(1,1,0):Q(1,2),(1,1,4):Q(1,2)}
        assert phi==[(2*p,2),(0,2),(0,0)]
        assert tau==(0 if p>=Q(1,2) else 1)
    print('PASS: 99 exact rational populations; identical joint loss law, PFI, threshold')

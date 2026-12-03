from fractions import Fraction as F
from itertools import product

def E(values, probs):
    return sum(v*p for v,p in zip(values, probs))

def project(rows, probs, values, remove):
    keys=[tuple(x[j] for j in range(len(x)) if j not in remove) for x in rows]
    return [sum(p*v for p,v,k in zip(probs,values,keys) if k==key)/sum(p for p,k in zip(probs,keys) if k==key) for key in keys]

def q(rows, probs, v, remove):
    return [a-b for a,b in zip(v,project(rows,probs,v,remove))]

checks=0
# On-support conditional resampling, including exact duplicate inputs.
for rho in [F(0),F(1,2),F(1)]:
    rows=[x for x in product([-1,1],repeat=3) if 1+rho*x[0]*x[2]>0]
    probs=[(1+rho*x[0]*x[2])/8 for x in rows]
    for a,b,c in product([-1,0,1],repeat=3):
        m=[a*x[0]+b*x[1]+c*x[0]*x[2] for x in rows]
        for u,v in product([-1,0,1],repeat=2):
            f=[u*x[0]+v*x[1]+x[2] for x in rows]
            for remove in [(0,),(1,),(2,),(0,2)]:
                qm=q(rows,probs,m,remove); qf=q(rows,probs,f,remove)
                J=E([x*x for x in qm],probs); T=E([x*x for x in qf],probs)
                pfi=F(0)
                for i,x in enumerate(rows):
                    ids=[j for j,z in enumerate(rows) if all(x[k]==z[k] for k in range(3) if k not in remove)]
                    mass=sum(probs[j] for j in ids)
                    pfi+=sum(probs[i]*probs[j]/mass*((m[i]-f[j])**2-(m[i]-f[i])**2) for j in ids)
                cross=E([x*y for x,y in zip(qm,qf)],probs)
                assert pfi==2*cross; checks+=1
                assert J==pfi-T+E([(x-y)**2 for x,y in zip(qm,qf)],probs); checks+=1
                assert 0<=J<=E([(x-E(m,probs))**2 for x in m],probs); checks+=1
# Duplicate feature example: f=m=2X1+X2, X3=X1.
rows=[(u,v,u) for u,v in product([-1,1],repeat=2)]; probs=[F(1,4)]*4
m=[2*x[0]+x[1] for x in rows]
imp=lambda r:E([x*x for x in q(rows,probs,m,r)],probs)
assert [imp(r) for r in [(0,),(1,),(2,),(0,2)]]==[0,1,0,4];checks+=1
# Nonduplicate correlation reverses standardized linear ranking.
rho=F(1,2);rows=list(product([-1,1],repeat=3));probs=[(1+rho*x[0]*x[2])/8 for x in rows];m=[F(11,10)*x[0]+x[1] for x in rows]
assert imp((0,))==F(363,400)<imp((1,))==1;checks+=1
# Opposite prediction sign: same energy report, opposite conditional PFI.
qm=q(rows,probs,m,(0,)); qneg=q(rows,probs,[-x for x in m],(0,))
assert E([x*x for x in qm],probs)==E([x*x for x in qneg],probs)==F(363,400);checks+=1
assert 2*E([x*y for x,y in zip(qm,qneg)],probs)==-2*F(363,400);checks+=1
print('checks',checks,'duplicate J=(0,1,0), group=4; correlated J1=363/400, J2=1')

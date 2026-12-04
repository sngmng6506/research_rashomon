from fractions import Fraction as F
from itertools import combinations_with_replacement

def threshold(b,r,gamma):
    a=tuple(abs(x) for x in b)
    knots=sorted(set([F(0)]+[x*y for x,y in zip(a,r)]))
    for lo,hi in zip(knots,knots[1:]):
        active=[i for i in range(len(a)) if a[i]*r[i]>lo]
        t=gamma*sum(a[i]/r[i] for i in active)/(1+gamma*sum(1/r[i]**2 for i in active))
        if lo<=t<=hi: break
    else: t=F(0)
    c=tuple((1 if x>=0 else -1)*max(F(0),abs(x)-t/y) for x,y in zip(b,r))
    return t,c

def objective(b,r,c,g):
    return max(y*abs(x-z) for x,y,z in zip(b,r,c))**2+g*sum(z*z for z in c)

count=cases=0
for d in range(1,5):
 for b in combinations_with_replacement(map(F,[-2,-1,0,1,2]),d):
  for r in [tuple([F(1)]*d),tuple(F(1,i+1) for i in range(d))]:
   for g in [F(1,10),F(1),F(3)]:
    t,c=threshold(b,r,g); cases+=1
    assert all(y*abs(x-z)<=t for x,y,z in zip(b,r,c));count+=1
    assert t==g*sum(max(F(0),abs(x)-t/y)/y for x,y in zip(b,r));count+=1
    v=objective(b,r,c,g)
    assert v<=objective(b,r,b,g) and v<=objective(b,r,[F(0)]*d,g);count+=1
    for j in range(21):
     u=max(abs(x)*y for x,y in zip(b,r))*F(j,20)
     q=tuple((1 if x>=0 else -1)*max(F(0),abs(x)-u/y) for x,y in zip(b,r))
     assert v<=objective(b,r,q,g);count+=1
b=(F(1),F(-1));r=(F(1),F(1,4));g=F(1)
t,c=threshold(b,r,g); assert (t,c)==(F(1,2),(F(1,2),F(0)));count+=1
assert objective(b,r,c,g)==F(1,2);count+=1
_,iso=threshold(b,(F(1),F(1)),g);assert objective(b,r,iso,g)==F(2,3);count+=1
for s2 in [F(1,100),F(1,10),F(1),F(2)]:
 for eps in [F(1,10),F(1),F(3)]:
  c=eps**2/(eps**2+4*s2*eps+4*s2**2)
  risk=lambda a: eps**2*(1-a)**2+(4*s2*eps+4*s2**2)*a*a
  assert all(risk(c)<=risk(F(j,100)) for j in range(101));count+=1
  assert risk(c)==eps**2*(1-c);count+=1
print('cases',cases,'assertions',count,'anisotropic',t,'risk',F(1,2),'isotropic',F(2,3))

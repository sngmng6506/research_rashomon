from math import erfc,sqrt,tanh
from itertools import product
from fractions import Fraction as F

def tail(x): return erfc(x/sqrt(2))/2
n=0
for a,b,s,t in product([.1,.5,1,2],[.1,.2,.5,1],[.2,.5,1],[.2,.5,1]):
 p,q=tail(a/s),tail(b/t)
 r=p+q-2*p*q
 assert p*(1-2*q)>0 and q*(1-2*p)>0 and r<=.5 and r>=max(p,q)-1e-15; n+=1
 for u,v in product([a,2*a,-a,-2*a],[b,2*b,-b,-2*b]):
  x,y=tail(abs(u)/s),tail(abs(v)/t)
  assert x+y-2*x*y<=r+1e-15;n+=1
 for x,y in product([-1.,-.1,.1,1.],repeat=2):
  post=tanh(a*x/s**2)*tanh(b*y/t**2)
  assert (post>0)==(x*y>0);n+=1
c=F(13,20); h=F(3,5); radius=F(17,20); a=F(1,2);b=F(1,5)
assert c-radius<0 and c*c>radius*radius-h*h;n+=1
for v in [-b,b]:
 for w in [-h,h]:
  assert (a-c)**2+(v-w)**2<radius**2;n+=1
for i,j in product(range(-20,41),range(-20,21)):
 u,v=F(i,20),F(j,20)
 if all((u-c)**2+(v-w)**2<=radius**2 for w in [-h,h]):
  assert u>0 and (u-c)**2+v*v<=radius**2-h*h;n+=1
p,q=tail(1),tail(1)
print('checks',n,'u_min',float(c)-sqrt(float(radius**2-h**2)),'raw',p+q-2*p*q,'certified',q,'relative',1-q/(p+q-2*p*q))

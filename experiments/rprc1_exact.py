from fractions import Fraction as F
from itertools import product

def dot(a,b): return sum(x*y for x,y in zip(a,b))/F(len(a))
def add(a,b): return [x+y for x,y in zip(a,b)]
def sub(a,b): return [x-y for x,y in zip(a,b)]
def scale(a,c): return [c*x for x in a]
X=list(product([-1,1],repeat=2)); x1=[F(x[0]) for x in X]; x2=[F(x[1]) for x in X]; x12=[a*b for a,b in zip(x1,x2)]
def B(v): return sub(scale(x1,dot(x1,v)),scale(x2,dot(x2,v)))
def D(v): return dot(v,B(v))
count=0
for phi in [x1,x2,x12,[F(1),F(1),F(1),F(-1)]]:
    bp=B(phi); a=dot(phi,bp)
    kernel=[[phi[i]*bp[j]+bp[i]*phi[j]-a*phi[i]*phi[j] for j in range(4)] for i in range(4)]
    for g in [x1,x2,add(scale(x1,F(4,5)),x2)]:
      for e in [scale(x1,F(1,5)),scale(x2,F(-1,3)),add(scale(x1,F(1,5)),scale(x12,F(2,7)))]:
        m=add(g,e); q=sub(e,scale(phi,dot(phi,e)))
        for noise in [F(0),F(1,3)]:
          atoms=list(product(range(4),[-1,1])); bg=B(g)
          first=[]; both=[]
          for (i,s),(j,t) in product(atoms,repeat=2):
            r=e[i]+s*noise; u=e[j]+t*noise
            v=D(g)+bg[i]*r+bg[j]*u
            first.append(v); both.append(v+r*kernel[i][j]*u)
          assert sum(first)/len(first)==D(m)-D(e); count+=1
          assert sum(both)/len(both)==D(m)-D(q); count+=1
m=add(scale(x1,F(101,100)),x2)
for c in [F(4,5),F(17,20),F(33,40)]:
    g=add(scale(x1,c),x2); e=sub(m,g)
    assert dot(e,e)<=F(1,20); count+=1
    assert D(g)<0; count+=1
    assert D(m)-D(e)<0; count+=1
    assert D(m)-D(sub(e,scale(x1,dot(x1,e))))==F(201,10000); count+=1
    print('coefficient',c,'risk',dot(e,e),'raw',D(g),'first',D(m)-D(e),'second',D(m))
print('assertions',count)

import numpy as np
from itertools import product
from fractions import Fraction as F

# Finite arbitrary joint law with both fine and coarse sigma-fields.
checks=0
cells=list(product(range(3),repeat=2))
p=[F(k,45) for k in range(1,10)]
def proj(f,keys):
    return [sum(p[j]*f[j] for j in range(9) if keys[j]==key)/sum(p[j] for j in range(9) if keys[j]==key) for key in keys]
def dot(f,g): return sum(w*x*y for w,x,y in zip(p,f,g))
def sub(f,g): return [x-y for x,y in zip(f,g)]
def norm(f): return dot(f,f)
keys=[[x[i] for x in cells] for i in (0,1)]
coarse=[[int(k>0) for k in key] for key in keys]
def D(f,i):return sub(proj(f,keys[i]),proj(f,coarse[i]))
for vals in product((-1,1),repeat=9):
    e=list(map(F,vals)); d=[D(e,i) for i in (0,1)]
    assert abs(norm(d[0])-norm(d[1]))<=norm(e);checks+=1
    assert norm(sub(d[0],d[1]))<=norm(e);checks+=1
    g=[F(2)]*9;m=[a+b for a,b in zip(g,e)]
    assert all(D(g,i)==[0]*9 for i in (0,1));checks+=1
    assert abs(norm(D(m,0))-norm(D(m,1)))<=norm(e);checks+=1
print('exact assertions',checks)

# Matched exploratory known-design continuous tasks. One frozen OLS anchor per replicate;
# pair direct projected anchor vs quantized projected anchor, same validation labels.
# X2=X1 with prob r else fresh independent uniform. E[X2|X1]=r X1 and conversely.
# True contrast .32*(1-r*r)/3. No known noise floor used for certificates.
rng=np.random.default_rng(61204);r=.6;truth=.32*(1-r*r)/3; L=.85

def data(n):
    x=rng.uniform(-1,1,n);z=np.where(rng.random(n)<r,x,rng.uniform(-1,1,n))
    y=.6*x+.2*z+.05*rng.choice([-1,1],n)
    return x,z,y

def eb(v,width,delta):
    n=len(v);t=np.log(4/delta)
    return np.sqrt(2*v.var(ddof=1)*t/n)+7*width*t/(3*(n-1))

for n in (128,512,2048):
    acc=np.zeros((3,3)); reps=300
    for _ in range(reps):
        x,z,y=data(128); a,b=np.linalg.lstsq(np.column_stack([x,z]),y,rcond=None)[0]
        scale=max(1,(abs(a)+abs(b))/.8);a/=scale;b/=scale
        x,z,y=data(n);g=a*x+b*z;h1=(a+r*b)*x;h2=(b+r*a)*z
        risk=(y-g)**2; eps=risk.mean()+eb(risk,(L+.8)**2,.025)
        for k,step in enumerate((0,.1,.4)):
            u=h1 if not step else np.round(h1/step)*step
            v=h2 if not step else np.round(h2/step)*step
            T=(y-v)**2-(y-u)**2
            rad=eb(T,2*(L+.8+step/2)**2,.025)
            bias=(np.sqrt(eps)+step/2)**2
            lo,hi=T.mean()-rad-bias,T.mean()+rad+bias
            acc[k]+=[lo<=truth<=hi,lo>0,hi-lo]
    print(n,truth,acc[:,0].astype(int).tolist(),acc[:,1].astype(int).tolist(),(acc[:,2]/reps).round(6).tolist())

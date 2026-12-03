from fractions import Fraction as F
from itertools import product


def dot(a,b): return sum(x*y for x,y in zip(a,b))
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def scale(c,a): return tuple(c*x for x in a)
def project(a,u): return scale(dot(a,u)/dot(u,u),u)
def gram(a,b): return ((dot(a,a),dot(a,b)),(dot(b,a),dot(b,b)))
def solve2(G,y):
    a,b=G[0]; c,d=G[1]; det=a*d-b*c
    return ((d*y[0]-b*y[1])/det,(a*y[1]-c*y[0])/det)

def solve(A,y):
    a=[list(map(F,row))+[F(v)] for row,v in zip(A,y)]; n=len(a)
    for k in range(n):
        i=next(i for i in range(k,n) if a[i][k]); a[k],a[i]=a[i],a[k]
        v=a[k][k]; a[k]=[x/v for x in a[k]]
        for i in range(n):
            if i!=k:
                v=a[i][k]; a[i]=[x-v*z for x,z in zip(a[i],a[k])]
    return tuple(row[-1] for row in a)

def energy(f): return (f[0]**2+f[1]**2,f[2]**2+f[3]**2)

checks=cases=0
# Noncommuting rank-one projection families, known subspaces spanning R^3.
# Verify frame inversion and self-orthogonality for a finite exact grid.
for dirs in [((1,0,0),(0,1,0),(0,0,1)),((1,0,0),(1,1,0),(0,1,1)),((1,1,0),(1,-1,1),(0,1,1))]:
    us=[tuple(map(F,u)) for u in dirs]
    S=[[sum(u[i]*u[j]/dot(u,u) for u in us) for j in range(3)] for i in range(3)]
    for t in product(range(-2,3),repeat=3):
        m=tuple(map(F,t)); fs=[project(m,u) for u in us]
        z=tuple(sum(f[j] for f in fs) for j in range(3))
        assert solve(S,z)==m; checks+=1
        for f in fs:
            assert dot(sub(m,f),f)==0; checks+=1
        cases+=1
# Independent fair U,V,W,T; feature 1=(U,V), feature 2=(W,T).
m=(F(1),F(1),F(6,5),F(0)); mp=add(m,(F(0),F(0),F(0),F(1)))
f=(m[0],F(0),m[2],F(0)); g=(F(0),m[1],m[2],F(0))
assert energy(f)==energy(g)==(F(1),F(36,25)); checks+=1
assert energy(m)==(F(2),F(36,25)) and energy(mp)==(F(2),F(61,25)); checks+=1
for target in (m,mp):
    assert (target[0],F(0),target[2],F(0))==f and (F(0),target[1],target[2],F(0))==g; checks+=1
    assert dot(sub(target,f),f)==dot(sub(target,g),g)==0; checks+=1
G=gram(f,g); w=solve2(G,(dot(f,f),dot(g,g)))
h=add(scale(w[0],f),scale(w[1],g))
assert w==(F(61,97),F(61,97)); checks+=1
assert dot(sub(m,h),f)==dot(sub(m,h),g)==0; checks+=1
assert dot(sub(mp,h),f)==dot(sub(mp,h),g)==0; checks+=1
assert energy(h)[0]<energy(h)[1]; checks+=1
rec=(f[0],g[1],(f[2]+g[2])/2,F(0))
assert rec==m and energy(rec)[0]>energy(rec)[1]; checks+=1
assert dot(sub(m,h),sub(m,h))==F(36,97); checks+=1
print('cases',cases,'checks',checks,'weights',w,'raw',energy(f),'span',energy(h),'covered',energy(rec),'hidden',energy(mp))

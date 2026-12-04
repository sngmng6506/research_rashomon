from fractions import Fraction as F
from itertools import product

# Known independent fair signs; orthonormal coordinate basis, B=diag(1,-1).
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def B(a): return (a[0],-a[1])
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def scale(a,c): return tuple(x*c for x in a)
def D(a): return dot(a,B(a))
def mean(x): return sum(x)/F(len(x))
def cov(a,b): return mean([x*y for x,y in zip(a,b)])-mean(a)*mean(b)
count=0
for m,g,phi,noise in product([(F(101,100),F(1)),(F(1),F(2))],[(F(33,40),F(1)),(F(81,100),F(4,5))],[(F(1),F(0)),(F(0),F(1)),(F(3,5),F(4,5))],[F(0),F(1,3)]):
    e=sub(m,g); p=scale(phi,dot(phi,e)); q=sub(e,p)
    def C(a): return sub(add(scale(phi,dot(phi,B(a))),B(scale(phi,dot(phi,a)))),scale(phi,D(phi)*dot(phi,a)))
    a=D(e); c=dot(e,C(e)); d=D(m)
    assert c==a-D(q); count+=1
    atoms=[(x,dot(e,x)+s*noise) for x in product([-1,1],repeat=2) for s in [-1,1]]
    H=[D(g)+2*dot(B(g),x)*r for x,r in atoms]
    h1=[r*dot(C(e),x)-c for x,r in atoms]
    pairs=list(product(range(len(atoms)),repeat=2))
    ker=[atoms[i][1]*atoms[j][1]*dot(atoms[i][0],C(atoms[j][0])) for i,j in pairs]
    h2=[k-c-h1[i]-h1[j] for k,(i,j) in zip(ker,pairs)]
    assert mean(H)==d-a and mean(ker)==c;count+=1
    assert mean(h1)==0 and mean(h2)==0;count+=1
    assert all(mean([h2[i*len(atoms)+j] for j in range(len(atoms))])==0 for i in range(len(atoms)));count+=1
    for n in [2,3]:
      sample_indices=list(product(range(len(atoms)),repeat=n))
      for lam in [F(0),F(1,2),F(1)]:
        vals=[mean([H[i] for i in inds])+lam*mean([ker[inds[u]*len(atoms)+inds[v]] for u in range(n) for v in range(n) if u!=v]) for inds in sample_indices]
        var=cov(vals,vals)
        psi=[h+2*lam*k for h,k in zip(H,h1)]
        exact_var=cov(psi,psi)/n+2*lam**2*mean([v*v for v in h2])/F(n*(n-1))
        assert var==exact_var;count+=1
        assert mean([(v-d)**2 for v in vals])==(lam*c-a)**2+exact_var;count+=1
    n=3
    A=c*c+4*cov(h1,h1)/n+2*mean([v*v for v in h2])/F(n*(n-1))
    N=a*c-2*cov(H,h1)/n
    lam=min(F(1),max(F(0),N/A)) if A else F(0)
    mse=lambda l: (l*c-a)**2+cov([h+2*l*k for h,k in zip(H,h1)],[h+2*l*k for h,k in zip(H,h1)])/n+2*l*l*mean([v*v for v in h2])/F(n*(n-1))
    assert all(mse(lam)<=mse(F(k,10)) for k in range(11));count+=1
# Asymptotic failure: signed bias cancellation destroyed by correcting negative direction.
m=(F(101,100),F(1));g=(F(81,100),F(4,5));e=sub(m,g)
for s in [-1,1]:
    f=add(g,(F(0),s*F(1,50)))
    assert dot(sub(m,f),sub(m,f))<=F(1,10);count+=1
assert D(m)==F(201,10000) and D(e)==0;count+=1
q=(e[0],F(0))
assert D(m)-D(q)==-F(199,10000);count+=1
print('assertions',count,'counterexample',D(m),D(m)-D(e),D(m)-D(q))

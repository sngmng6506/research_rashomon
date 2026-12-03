from fractions import Fraction as F
from itertools import product, combinations


def rank(rows, n):
    a = [list(map(F, r)) for r in rows]
    k = 0
    for j in range(n):
        pivot = next((i for i in range(k, len(a)) if a[i][j]), None)
        if pivot is None:
            continue
        a[k], a[pivot] = a[pivot], a[k]
        z = a[k][j]
        a[k] = [x/z for x in a[k]]
        for i in range(k+1, len(a)):
            z = a[i][j]
            a[i] = [x-z*y for x,y in zip(a[i], a[k])]
        k += 1
    return k


def sub(a,b): return [[x-y for x,y in zip(r,s)] for r,s in zip(a,b)]
def mul(a,v): return tuple(sum(x*y for x,y in zip(r,v)) for r in a)
def stack(mats): return [r for a in mats for r in a]

checks=cases=0
for d in range(2,5):
    grid=list(product((-1,1), repeat=d))
    for name,weights in [('independent',[F(1) for x in grid]),
                         ('correlated',[F(1)+F(x[0]*x[1],2) for x in grid]),
                         ('duplicate',[F(1+x[0]*x[1]) for x in grid])]:
        rows=[x for x,p in zip(grid,weights) if p]
        p=[p/sum(weights) for p in weights if p]
        n=len(rows)
        I=[[F(i==j) for j in range(n)] for i in range(n)]
        P=[]
        for k in range(d):
            mask=[[all(x[l]==y[l] for l in range(d) if l!=k) for y in rows] for x in rows]
            P.append([[p[j]/sum(p[t] for t in range(n) if r[t]) if r[j] else F(0) for j in range(n)] for r in mask])
        B=[sub(P[j],P[i]) for i,j in combinations(range(d),2)]
        K=n-rank(stack(B),n)
        common_range=n-rank(stack([sub(I,a) for a in P]),n)
        common_null=n-rank(stack(P),n)
        assert K==common_range+common_null;checks+=1
        if name=='independent':
            assert K==2;checks+=1
            assert all(n-rank(a,n)==n//2 for a in B);checks+=1
            full=tuple(F(__import__('math').prod(x)) for x in rows)
            assert all(not any(mul(a,full)) for a in B);checks+=1
        # Exhaust all ternary function vectors on up to eight support points.
        if n<=8:
            def dot(u,v): return sum(w*x*y for w,x,y in zip(p,u,v))
            for h0 in product((-1,0,1),repeat=n):
                h=tuple(map(F,h0))
                for a in B:
                    bh=mul(a,h)
                    if not any(bh):
                        assert dot(h,bh)==0;checks+=1
                    elif dot(h,bh):
                        # m=0: tie versus nonzero sign
                        assert dot(h,bh)!=0;checks+=1
                    else:
                        # m=bh: q(m+h)-q(m)=2||bh||^2, and large +/- translations flip strict signs.
                        m=bh; qm=dot(m,mul(a,m)); c=dot(m,bh)
                        t=abs(qm)/(2*c)+1
                        vp=tuple(x+t*y for x,y in zip(m,h)); vm=tuple(x-t*y for x,y in zip(m,h))
                        assert dot(vp,mul(a,vp))>0>dot(vm,mul(a,vm));checks+=1
                    cases+=1
        print(d,name,'support',n,'kernel',K,'common_range',common_range,'common_null',common_null)
print('cases',cases,'checks',checks)

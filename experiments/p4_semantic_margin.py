from fractions import Fraction as F
from itertools import product

# Exact conditional SHAP on a two-feature finite probability space.
def make_case(rows, probs):
    def cond(f, j):
        out=[]
        for x in rows:
            idx=[i for i,y in enumerate(rows) if x[j]==y[j]]
            den=sum(probs[i] for i in idx)
            out.append(sum(probs[i]*f[i] for i in idx)/den if den else F(0))
        return out
    def shap(f):
        mean=sum(p*z for p,z in zip(probs,f)); a,b=cond(f,0),cond(f,1)
        return tuple(tuple((s-mean+z-t)/2 for s,z,t in zip(c,f,d)) for c,d in [(a,b),(b,a)])
    def score(f):
        return tuple(sum(p*abs(z) for p,z in zip(probs,phi)) for phi in shap(f))
    def norm2(f): return sum(p*z*z for p,z in zip(probs,f))
    return shap,score,norm2

checks=cases=0
rows=list(product((-1,1),repeat=2))
for rho in (F(0), F(1,2), F(1), F(-1,2)):
    probs=[(1+rho*x*y)/4 for x,y in rows]
    shap,score,norm2=make_case(rows,probs)
    pool=[tuple(map(F,f)) for f in product((-1,0,1),repeat=4)]
    stats=[(f,shap(f),score(f)) for f in pool]
    for f,sf,rf in stats:
        for g,sg,rg in stats:
            e=tuple(x-y for x,y in zip(f,g)); D=norm2(e)
            E=sum(norm2(tuple(x-y for x,y in zip(a,b))) for a,b in zip(sf,sg))
            assert E<=D;checks+=1
            df=rf[0]-rf[1]; dg=rg[0]-rg[1]
            assert (df-dg)**2<=2*D;checks+=1
            if dg*dg>2*D:
                assert df*dg>0;checks+=1
            cases+=1
# Sharpness of sqrt(2) pair contrast Lipschitz constant.
shap,score,norm2=make_case(rows,[F(1,4)]*4)
f=tuple(F(3*x+2*y) for x,y in rows); g=tuple(F(4*x+y) for x,y in rows)
a,b=score(f),score(g)
assert ((a[0]-a[1])-(b[0]-b[1]))**2==2*norm2(tuple(x-y for x,y in zip(f,g)));checks+=1
# Standardized-coefficient / mean-absolute conditional SHAP disagreement.
rows=list(product((-2,0,2),(-1,1)))
probs=[(F(3,4) if x==0 else F(1,8))/2 for x,y in rows]
shap,score,norm2=make_case(rows,probs)
f=tuple(F(3,2)*x+y for x,y in rows)
g=tuple(z+F(1,20)*x*y for z,(x,y) in zip(f,rows))
rf,rg=score(f),score(g);D=norm2(tuple(x-y for x,y in zip(f,g)))
assert rf==rg==(F(3,4),F(1));checks+=1
assert D==F(1,400) and (rg[0]-rg[1])**2>2*D;checks+=1
print('cases',cases,'checks',checks,'coef',(F(3,2),F(1)),'shap',rg,'prediction_gap_squared',D)

from fractions import Fraction as F
from itertools import product
from collections import defaultdict, Counter


def mean(v): return sum(v)/F(len(v))
def var(v): return mean([(x-mean(v))**2 for x in v])
def cov(v,w): return mean([(x-mean(v))*(y-mean(w)) for x,y in zip(v,w)])
def rank_error(scores,n):
    dist={F(0):1}; counts=Counter(scores)
    for _ in range(n):
        new=defaultdict(int)
        for u,nu in dist.items():
            for v,nv in counts.items(): new[u+v]+=nu*nv
        dist=new
    return F(sum(c for x,c in dist.items() if x<=0),len(scores)**n)

# The independent fair signs X1, X2 and observation noise sign S generate 8 equiprobable atoms.
# Reduced predictors are frozen; both have the same constant approximation error d.
# Thus pairwise approximation bias cancels, though neither is oracle when d>0.
count=0
for beta,t,c,d,noise in product([F(11,10),F(3,2)], [F(1,5),F(1,3)], [F(1,5),F(2,5)], [F(0),F(1,20)], [F(0),F(1,100),F(1,10)]):
    X=list(product([-1,1],repeat=3)); m=[beta*x+y+t*x*y for x,y,s in X]; Y=[z+noise*s for z,(x,y,s) in zip(m,X)]
    hi=[y+d for x,y,s in X]; hj=[beta*x+d for x,y,s in X]
    a=[2*(j-i) for i,j in zip(hi,hj)]; b=[i*i-j*j for i,j in zip(hi,hj)]
    fa=[z+c*(x==y) for z,(x,y,s) in zip(m,X)]; fb=[z+c*(x!=y) for z,(x,y,s) in zip(m,X)]
    L=[(z-i)**2-(z-j)**2 for z,i,j in zip(Y,hi,hj)]
    D=beta**2-1
    assert mean(L)==D;count+=1
    assert mean([(z-u)**2 for z,u in zip(m,fa)])==mean([(z-u)**2 for z,u in zip(m,fb)])==c*c/2;count+=1
    assert L==[u*z+v for u,z,v in zip(a,Y,b)];count+=1
    rlo=(beta-1)**2; rhi=(beta+1)**2
    wstar=rhi/(rlo+rhi)
    controls=[]
    for w in [F(0),F(1,2),F(1),wstar]:
        g=[w*u+(1-w)*v for u,v in zip(fa,fb)]
        z=[u*v+b0 for u,v,b0 in zip(a,g,b)]
        T=[ell-z0+mean(z) for ell,z0 in zip(L,z)]
        assert mean(T)==D;count+=1
        ae=[u*(v-h) for u,v,h in zip(a,m,g)]
        assert var(T)==mean([u*u*noise**2 for u in a])+var(ae);count+=1
        assert var(T)==2*noise**2*(rlo+rhi)+2*c*c*(rlo*w*w+rhi*(1-w)**2);count+=1
        # finite independent unlabeled sample: identity and oracle scalar shrinkage
        for n,N in [(1,1),(2,5),(10,100)]:
            # For an arbitrary fixed z, the best scalar is cov(L,z)/[(1+n/N)var(z)]
            if var(z)>0:
                lam=F(N,N+n)*cov(L,z)/var(z)
                objective=lambda l:var([ell-l*z0 for ell,z0 in zip(L,z)])/n+l*l*var(z)/N
                assert objective(lam)<=objective(F(0)) and objective(lam)<=objective(F(1));count+=1
                assert objective(lam)==var(L)/n-cov(L,z)**2/(n*(1+F(n,N))*var(z));count+=1
        controls.append(T)
    assert var(controls[-1])<var(controls[1]);count+=1
    # exact coefficient minimizer over convex weights
    for k in range(11):
        w=F(k,10)
        assert rlo*wstar*wstar+rhi*(1-wstar)**2<=rlo*w*w+rhi*(1-w)**2;count+=1
    if (beta,t,c,d,noise)==(F(11,10),F(1,5),F(2,5),F(1,20),F(1,100)):
        print('fixture D',D,'risk',c*c/2,'wstar',wstar)
        for name,arr in [('paired',L),('ordinary',controls[1]),('model_A',controls[2]),('model_B',controls[0]),('target',controls[-1])]:
            print(name,'var',var(arr),float(var(arr)),'error',[(n,str(rank_error(arr,n)),float(rank_error(arr,n))) for n in [1,2,4,8]])
print('assertions',count)

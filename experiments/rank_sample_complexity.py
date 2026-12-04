from fractions import Fraction as F
from itertools import product

checks = 0
for M in (1,2,3):
    for a,b in ((1,2),(2,1),(-1,1)):
        for h in product((-1,0,1),repeat=M):
            for mode in (0,1):
                z = [(w,x,y,a*x+b*y+h[w]*(x*y if mode else 1))
                     for w in range(M) for x,y in product((-1,1),repeat=2)]
                N = len(z)
                L = max(abs(v[3]) for v in z)
                def kernel(u,v):
                    w,x,y,t=u; W,X,Y,T=v
                    return M*(w==W)*t*T*(x*X+x*y*X*Y)
                def rank(u,v):
                    _,x,y,t=u; _,X,Y,T=v
                    return t*T*(x*X-y*Y)
                for K,target,factor in ((kernel,a*a+mode*F(sum(t*t for t in h),M),M),
                                         (rank,a*a-b*b,1)):
                    g=[F(sum(K(u,v) for v in z),N) for u in z]
                    second=F(sum(K(u,v)**2 for u in z for v in z),N*N)
                    assert sum(g)/N==target
                    assert sum(t*t for t in g)/N<=L**4
                    assert second<=2*factor*L**4
                    checks+=3
for M in range(1,5):
    for n in range(1,5):
        seq=list(product(range(M),repeat=n))
        no_collision=F(sum(len(set(w))==n for w in seq),len(seq))
        assert no_collision>=1-F(n*(n-1),2*M)
        checks+=1
print(f'RR7 checks={checks}')

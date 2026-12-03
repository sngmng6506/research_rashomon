from fractions import Fraction as F
from itertools import product, combinations
from math import log, sqrt


def check():
    checks = 0
    # Population linear anchor g=X1, true m=g+2 X_T W_J.
    for M in range(2, 8):
        xs = list(product((-1, 1), repeat=M+2))
        for j in range(M):
            for t in (0, 1):
                ys = [x[0]+2*x[t]*x[j+2] for x in xs]
                N = len(xs)
                for k in range(M):
                    z = F(sum((y-x[0])*(x[0]-x[1])*x[k+2] for x,y in zip(xs,ys)),N)
                    assert z == (2*(1-2*t) if j==k else 0); checks+=1
                # All linear coefficients and both intrinsic removal scores.
                assert [F(sum(y*x[k] for x,y in zip(xs,ys)),N) for k in range(M+2)] == [1]+[0]*(M+1); checks+=1
                J=[]
                for k in (0,1):
                    J.append(F(sum((y-( (0 if k==0 else x[0]) + (0 if k==t else 2*x[t]*x[j+2]) ))**2 for x,y in zip(xs,ys)),N))
                assert J==([5,0] if t==0 else [1,4]); checks+=1
        for r in (F(1,M),F(1,2)+F(1,2*M),F(1)):
            posterior=[r]+[(1-r)/(M-1)]*(M-1)
            I=log(M)+sum(float(v)*log(float(v)) for v in posterior if v)
            for k in range(1,M+1):
                hit=max(sum(posterior[j] for j in S) for S in combinations(range(M),k))
                assert hit==r+(k-1)*(1-r)/(M-1);checks+=1
                gain=(hit-F(k,M))/2
                assert gain==(r-F(1,M))*(M-k)/(2*(M-1));checks+=1
                assert float(gain)<=.5*sqrt(max(0,I)/2)+1e-12;checks+=1
    # Side information can change posterior without changing optimal query.
    p=[F(4,5),F(1,5)]; pk=[[F(7,10),F(3,10)],[F(9,10),F(1,10)]]
    assert [sum(z[i] for z in pk)/2 for i in range(2)]==p;checks+=1
    assert sum(max(z) for z in pk)/2==max(p);checks+=1
    I=sum(float(z[i])/2*log(float(z[i]/p[i])) for z in pk for i in range(2))
    assert I>0;checks+=1
    print('checks',checks,'zero-gain positive MI',I)
    M=20;r=F(3,4)
    for k in (1,2,5,10,20):
        hit=r+(k-1)*(1-r)/(M-1)
        print('M',M,'k',k,'no_K_error',float((1-F(k,M))/2),'K_error',float((1-hit)/2))

if __name__=='__main__':check()

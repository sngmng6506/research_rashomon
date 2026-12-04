from fractions import Fraction as F
from itertools import product, combinations
from math import factorial

def mean(a): return sum(a)/F(len(a))
def mul(a,b): return [x*y for x,y in zip(a,b)]
def norm2(a): return mean(mul(a,a))
def sub(a,b): return [x-y for x,y in zip(a,b)]
def cond(a, X, S):
    groups={}
    keys=[tuple(x[j] for j in S) for x in X]
    for k,v in zip(keys,a): groups.setdefault(k,[]).append(v)
    return [mean(groups[k]) for k in keys]

d=3; X=list(product([-1,1],repeat=d)); ids=tuple(range(d)); subsets=[s for k in range(d+1) for s in combinations(ids,k)]
from math import prod
basis={s:[F(prod(x[j] for j in s)) for x in X] for s in subsets}
count=cases=0
# Deterministic diverse Walsh polynomials; independently calculate SHAP from coalition expectations.
for co in product([-1,0,1],repeat=4):
    coeff=dict(zip(subsets[1:],list(co)+[1,-2,2])); f=[sum(coeff[s]*basis[s][i] for s in coeff) for i in range(len(X))]
    m=[v+F(x[0],3)-F(x[1]*x[2],4) for v,x in zip(f,X)]
    P={s:cond(f,X,s) for s in subsets}; cases+=1
    for j in ids:
        q=sub(f,P[tuple(i for i in ids if i!=j)]); qm=sub(m,cond(m,X,tuple(i for i in ids if i!=j)))
        phi=[F(0)]*len(X)
        for S in subsets:
            if j in S: continue
            v=P[tuple(sorted(S+(j,)))]; w=P[S]; weight=F(factorial(len(S))*factorial(d-len(S)-1),factorial(d))
            phi=[a+weight*(b-c) for a,b,c in zip(phi,v,w)]
        expected=[sum(F(coeff[s],len(s))*basis[s][i] for s in coeff if j in s) for i in range(len(X))]
        assert phi==expected;count+=1
        S2=norm2(phi); T=norm2(q)
        assert T==sum(F(coeff[s]**2) for s in coeff if j in s);count+=1
        assert S2==sum(F(coeff[s]**2,len(s)**2) for s in coeff if j in s);count+=1
        assert T==S2+sum((1-F(1,len(s)**2))*coeff[s]**2 for s in coeff if j in s);count+=1
        A=mean([abs(v) for v in phi]); assert S2==A*A*(S2/(A*A)) if A else S2==0;count+=1
        e=sub(m,f); qe=sub(e,cond(e,X,tuple(i for i in ids if i!=j)))
        assert norm2(qm)==T+2*mean(mul(q,e))+norm2(qe);count+=1
        assert mean(mul(q,e))==mean(mul(q,qe));count+=1
# shape reversal: 16 equally likely X1 states, X2 independently fair
X=[(x,y) for x in [-4,4]+[0]*14 for y in [-1,1]]
a=[F(x) for x,y in X];b=[F(y) for x,y in X]
assert mean([abs(x) for x in a])==F(1,2) and mean([abs(y) for y in b])==1;count+=1
assert norm2(a)==2 and norm2(b)==1;count+=1
# same squared-SHAP vector/variance, different total-effect rank; exact energies need not be rational coefficient squares
S=[F(1),F(9,10),F(1)]
Ts=[]
for pair in [(0,2),(1,2)]:
    main=[v-F(int(j in pair),4) for j,v in enumerate(S)]
    assert all(v>=0 for v in main);count+=1
    assert sum(main)+1==F(17,5);count+=1
    assert [v+F(int(j in pair),4) for j,v in enumerate(main)]==S;count+=1
    Ts.append([v+int(j in pair) for j,v in enumerate(main)])
assert Ts[0][0]>Ts[0][1] and Ts[1][0]<Ts[1][1];count+=1
# Linear correlated binary design: sample equal 3/8, opposite 1/8
X=[(1,1)]*3+[(-1,-1)]*3+[(1,-1),(-1,1)]
f=[2*x+y for x,y in X]
for j,beta in enumerate([2,1]):
    xx=[F(x[j]) for x in X]; S=(1-j,)
    assert norm2(sub(f,cond(f,X,S)))==beta**2*norm2(sub(xx,cond(xx,X,S)));count+=1
print('cases',cases,'assertions',count,'same-report total scores',Ts)

"""Exact algebra and quantized-oracle checks, not an empirical benchmark."""
from fractions import Fraction as F
from itertools import combinations, product
import random


def rank(rows):
    a = [list(map(F, row)) for row in rows]
    if not a: return 0
    r = 0
    for j in range(len(a[0])):
        p = next((i for i in range(r, len(a)) if a[i][j]), None)
        if p is None: continue
        a[r], a[p] = a[p], a[r]
        a[r] = [x/a[r][j] for x in a[r]]
        for i in range(r+1,len(a)):
            k=a[i][j]
            if k: a[i]=[x-k*y for x,y in zip(a[i],a[r])]
        r+=1
        if r==len(a): break
    return r


def recover_tests():
    rng=random.Random(20261201)
    cases=0
    for d in range(1,9):
        pairs=list(combinations(range(d),2))
        subsets=[()]+[(j,) for j in range(d)]+pairs
        signs=[tuple(-1 if j in S else 1 for j in range(d)) for S in subsets]
        design=[[1,*s,*(s[i]*s[j] for i,j in pairs)] for s in signs]
        assert rank(design)==len(subsets)
        assert rank([[1,*[s[j]**2 for j in range(d)]] for s in signs])==1
        for h in (F(1,4),F(1),F(2)):
            b=[F(rng.randrange(-5,6),3) for _ in range(d)]
            off={ij:F(rng.randrange(-4,5),5) for ij in pairs}
            diag=[F(2*d+j) for j in range(d)]
            c=F(100*d)
            def risk(s):
                x=[h*z for z in s]
                return c-2*sum(a*z for a,z in zip(b,x))+sum(a*z*z for a,z in zip(diag,x))+2*sum(off[i,j]*x[i]*x[j] for i,j in pairs)
            y={S:risk(s) for S,s in zip(subsets,signs)}
            C={ij:(y[ij]-y[(ij[0],)]-y[(ij[1],)]+y[()])/4 for ij in pairs}
            assert all(C[ij]==2*h*h*off[ij] for ij in pairs)
            A=[(y[()]-y[(j,)])/2-sum(C[ij] for ij in pairs if j in ij) for j in range(d)]
            assert A==[-2*h*x for x in b]
            cases+=1
    return cases


def rounded(t, v, step):
    # Baseline removed; ties round upward. t denotes squared displacement.
    x=v*t/step+F(1,2)
    return x.numerator//x.denominator


def quantization_tests():
    flat=0; solved=0
    for step in (F(1,100),F(1,10),F(1)):
        for eps_ratio in (F(1,10),F(49,100)):
            eps=eps_ratio*step
            for v in (F(1),F(5,4),F(2)):
                assert rounded(eps/2,v,step)==0
                flat+=1
        for eps_ratio in (F(1),F(2),F(10)):
            eps=eps_ratio*step
            for v in (F(1),F(11,10),F(3,2),F(19,10),F(2)):
                lo,hi=step/4,step/2
                assert hi<=eps/2
                for _ in range(20):
                    mid=(lo+hi)/2
                    if rounded(mid,v,step)>=1: hi=mid
                    else: lo=mid
                tstar=step/(2*v)
                assert lo<=tstar<=hi
                lower,upper=step/(2*hi),step/(2*lo)
                assert lower<=v<=upper
                assert upper-lower<=F(2,2**20)
                solved+=1
    return flat,solved


if __name__=='__main__':
    a=recover_tests(); b,c=quantization_tests()
    print(f'PASS: {a} exact risk-design instances; {b} flat regimes; {c} quantized boundary searches')

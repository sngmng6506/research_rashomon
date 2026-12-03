from fractions import Fraction as F
from itertools import product

# Known product law: mean zero, variance one, E|X|=1/2.
support=(-2,0,2)
prob=(F(1,8),F(3,4),F(1,8))
rows=[(x,y,p*q) for (x,p),(y,q) in product(zip(support,prob),repeat=2)]

def f(t,x,y):
    a,b,c=t
    return a*x+b*y+c*x*y

def risk(m,t):
    return sum(p*(f(m,x,y)-f(t,x,y))**2 for x,y,p in rows)

def shap_report(t):
    # exact two-feature conditional/interventional game under independence
    a,b,c=t
    return tuple(sum(p*abs(z) for x,y,p in rows for z in [(a*x+c*x*y/2,b*y+c*x*y/2)[j]]) for j in range(2))

def normalized_report_formula(t):
    a,b,c=map(abs,t)
    return tuple(F(3,4)*z+F(1,4)*max(z,c) for z in (a,b))

def contrast(m):
    return m[0]**2-m[1]**2

def energy(t):
    return (t[0]**2,t[1]**2,t[2]**2)

checks=0
for t in product([F(i,2) for i in range(-6,7)],repeat=3):
    r=shap_report(t)
    assert tuple(2*x for x in r)==normalized_report_formula(t); checks+=1
    assert risk(t,(0,0,0))==sum(energy(t));checks+=1
    if t[2]**2<=3 and all(2*x>=2 for x in r):
        assert tuple(2*x for x in r)==tuple(abs(x) for x in t[:2]);checks+=1

B=F(3,4)
A=(F(2),F(1),F(0)); H=(F(3),F(2),F(1,2)); m=(F(5,2),F(3,2),F(1,4))
assert shap_report(H)==(F(3,2),F(1)); checks+=1
assert risk(m,A)==risk(m,H)==F(9,16)<B; checks+=1
assert contrast(m)==4;checks+=1
# A-only alternative; same rows and Y; report A unchanged, report H omitted.
m_a=(F(29,20),F(31,20),F(0)); H_a=m_a
# H-only alternative; report H unchanged, report A omitted.
m_h=(F(49,20),F(51,20),F(1,2)); A_h=(*m_h[:2],F(0))
for u,v,w in [(m_a,A,H_a),(m_h,A_h,H)]:
    assert risk(u,v)<=B and risk(u,w)<=B;checks+=1
    assert contrast(u)<0;checks+=1
    assert f(u,0,0)==f(v,0,0)==f(w,0,0)==0;checks+=1
# Joint absolute main amplitude lens. Midpoint=(5/2,3/2), radius^2=1/4.
feasible=0
for x,y in product([F(i,20) for i in range(81)],repeat=2):
    da=(x-2)**2+(y-1)**2; db=(x-3)**2+(y-2)**2
    if da<=B and db<=B:
        assert (x-F(5,2))**2+(y-F(3,2))**2<=F(1,4);checks+=1
        assert x-y>F(1,4) and x+y>F(13,4);checks+=1
        assert x*x-y*y>F(13,16);checks+=1
        feasible+=1
print('checks',checks,'lens grid points',feasible)
print('true contrast',contrast(m),'A-only alternative',contrast(m_a),'SHAP-only alternative',contrast(m_h),'joint certified contrast >',F(13,16))

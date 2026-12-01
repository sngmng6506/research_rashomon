"""Finite population diagnostic, no learned model or statistical inference."""
from fractions import Fraction as F
import json
import numpy as np
from scipy.special import expit, logit
from scipy.optimize import brentq, minimize

m_exact=[[F(1,6),F(2,7),F(4,9)],[F(3,8),F(6,11),F(12,17)]]
d_exact=[[sum(r)/3-(m_exact[0][j]+m_exact[1][j])/2 for j in range(3)] for r in m_exact]
poles=[p for i in range(2) for j in range(3) for p in [-m_exact[i][j]/d_exact[i][j],(1-m_exact[i][j])/d_exact[i][j]]]
assert len(set(poles))==12
m=np.array(m_exact,dtype=float).ravel(); d=np.array(d_exact,dtype=float).ravel(); s=logit(m)
x=np.repeat([0.,1.],3); z=np.tile([0,1,2],2)
V=np.column_stack([np.ones(6),x,z==1,z==2]); h=d/(m*(1-m))
W=np.column_stack([V,h]); Q=np.linalg.qr(W)[0]; assert np.linalg.matrix_rank(W)==5
assert np.linalg.norm(s-V@np.linalg.lstsq(V,s,rcond=None)[0])<1e-12

def risk(a):
    return np.mean(np.logaddexp(0,a)-np.logaddexp(0,s)-m*(a-s))
def contrast(a): return np.mean(d*a)
def bound(sign,eps):
    v=sign*d
    cap=min(np.where(v>0,(1-m)/v,-m/v))
    t=brentq(lambda t:risk(logit(m+t*v))-eps,0,cap*(1-1e-12),xtol=1e-14)
    full=logit(m+t*v); assert abs(risk(full)-eps)<1e-10
    # Independent convex restricted risk constrained optimization in the QR basis.
    def value(b): return -sign*contrast(s+Q@b)
    def jac(b): return -sign*(Q.T@d)/6
    def constraint(b): return eps-risk(s+Q@b)
    def cjac(b): return -Q.T@(expit(s+Q@b)-m)/6
    opt=minimize(value,np.zeros(5),jac=jac,constraints=[{'type':'ineq','fun':constraint,'jac':cjac}],method='SLSQP',options={'ftol':1e-13,'maxiter':2000})
    assert opt.success,opt.message
    restricted=s+Q@opt.x
    assert abs(risk(restricted)-eps)<1e-9
    # Independent KKT residual for restricted solution.
    grad=Q.T@(expit(restricted)-m)/6; objgrad=sign*Q.T@d/6
    lam=(objgrad@grad)/(grad@grad)
    assert lam>0 and np.linalg.norm(objgrad-lam*grad)<1e-7
    gap=sign*(contrast(full)-contrast(restricted)); residual=np.linalg.norm(full-Q@(Q.T@full))
    assert gap>=-1e-10
    return {'t':float(t*sign),'full':float(contrast(full)),'restricted':float(contrast(restricted)),'gap':float(gap),'endpoint_residual':float(residual)}
rows=[]
for e in [.001,.01,.05,.1]:
    plus=bound(1,e); minus=bound(-1,e)
    rows.append({'eps':e,'upper':plus,'lower':minus,'full_width':plus['full']-minus['full'],'restricted_width':plus['restricted']-minus['restricted']})
print(json.dumps({'m':m.tolist(),'d':d.tolist(),'distinct_poles':len(set(poles)),'base_rank':int(np.linalg.matrix_rank(V)),'augmented_rank':int(np.linalg.matrix_rank(W)),'rows':rows},indent=2))

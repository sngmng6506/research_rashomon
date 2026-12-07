import numpy as np
from scipy.special import ndtr
from scipy.integrate import quad
import json

def ball_vote(a,b,r):
    u=(a-b)/np.sqrt(2)/r; v=(a+b)/np.sqrt(2)/r
    def fun(x):
        h=np.sqrt(max(0,1-x*x)); p=np.clip((1+v/max(h,1e-300))/2,0,1)
        return 2*h/np.pi*(p if x+u>0 else 1-p)
    points=[-u]
    if abs(v)<1: points += [-np.sqrt(1-v*v),np.sqrt(1-v*v)]
    return quad(fun,-1,1,points=sorted(set(x for x in points if -1<x<1)),epsabs=1e-9)[0]

def run():
    rng=np.random.default_rng(14107); N=4000; tau=.3; s=.2; radius=.3
    beta=rng.normal(0,tau,(N,2)); z=beta+rng.normal(0,s,(N,2)); truth=(beta[:,0]**2>beta[:,1]**2).astype(float)
    lam=tau*tau/(tau*tau+s*s); sd=np.sqrt(lam)*s
    u=ndtr(lam*(z[:,0]-z[:,1])/(np.sqrt(2)*sd)); v=ndtr(lam*(z[:,0]+z[:,1])/(np.sqrt(2)*sd)); posterior=u*v+(1-u)*(1-v)
    votes=np.array([ball_vote(a,b,radius) for a,b in z]); hard=(z[:,0]**2>z[:,1]**2).astype(float)
    def report(p):return {'brier':float(np.mean((p-truth)**2)), 'excess_brier_vs_oracle':float(np.mean((p-posterior)**2)), 'accuracy':float(np.mean((p>.5)==truth))}
    result={'N':N,'seed':14107,'tau':tau,'s':s,'radius':radius,'metrics':{k:report(p) for k,p in [('anchor',hard),('rashomon_vote',votes),('posterior',posterior)]},'direction_disagreements':int(np.count_nonzero((votes>.5)!=(posterior>.5))),'same_observation_example':{'z':[.6,0.0],'vote':ball_vote(.6,0,.3),'posterior':float(ndtr(lam*.6/(np.sqrt(2)*sd))**2+ndtr(-lam*.6/(np.sqrt(2)*sd))**2)}}
    print(json.dumps(result,indent=2)); return result
if __name__=='__main__':run()

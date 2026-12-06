import numpy as np
from scipy.integrate import quad
from scipy.special import beta, betainc

def oracle(d, a, b):
    u,v=(a-b)/np.sqrt(2),(a+b)/np.sqrt(2)
    def cdf(t):
        return .5+.5*np.sign(t)*betainc(.5,d/2,min(1,t*t))
    def fun(x):
        s=np.sqrt(max(0,1-x*x))
        p=cdf(v/s) if s else float(v>0)
        return (1-x*x)**((d-1)/2)/beta(.5,(d+1)/2)*(p if x+u>0 else 1-p)
    pts=[-u]
    if abs(v)<1:
        pts.extend([-np.sqrt(1-v*v),np.sqrt(1-v*v)])
    return quad(fun,-1,1,points=sorted(set(t for t in pts if -1<t<1)),epsabs=1e-10)[0]

if __name__ == "__main__":
    rng=np.random.default_rng(20261207)
    for d in [2,10,100]:
        for a,b in [(0,0),(.3,.1),(.8,.1),(.4,.4)]:
            u,v=(a-b)/np.sqrt(2),(a+b)/np.sqrt(2)
            q=oracle(d,a,b)
            n=200000
            z=rng.normal(size=(n,2))
            w=z/np.sqrt((z*z).sum(1)+rng.chisquare(d,size=n))[:,None]
            p=np.mean((w[:,0]+u)*(w[:,1]+v)>0)
            print(d,a,b,q,p,abs(p-q))

"""Prospective balanced-design gap certification; no real-data outcomes.
Gaussian independent equal-variance errors; fixed cell proportions.
"""
import json
import numpy as np
import scipy
from scipy.special import roots_legendre
from scipy.stats import chi2, ncx2, ncf

DELTA = .05
SIGMA2 = .6

def powers(n, K, r, gap, alpha, order=128):
    nu, df = K-r, n-K
    a = n*gap/SIGMA2
    b = n*DELTA/SIGMA2
    # Known variance: reject G >= DELTA for small residual sum of squares.
    known = ncx2.cdf(ncx2.ppf(alpha, nu, b), nu, a)
    # Unknown variance: invert noncentral F and upper bound variance separately.
    # W = pure-error SSE / sigma^2 ~ chi2(df), independent of numerator.
    nodes, weights = roots_legendre(order)
    W = chi2.ppf((nodes+1)/2, df)
    crit = ncf.ppf(alpha/2, nu, df, b*chi2.ppf(alpha/2, df)/W)
    unknown = np.dot(weights/2, ncx2.cdf(crit*nu*W/df, nu, a))
    return float(known), float(unknown)

def run():
    rows=[]; grids=[]; max_quad=0.
    for d in (4,6,8):
        K,r=2**d,d+1
        for alpha in (.05,.01):
            for gap in (0.,.025,.04):
                grid=[]
                for rep in (2,4,8,16,32,64,128,256,512,1024):
                    n=K*rep
                    p=powers(n,K,r,gap,alpha)
                    q=powers(n,K,r,gap,alpha,256)
                    max_quad=max(max_quad,abs(p[1]-q[1]))
                    assert abs(p[1]-q[1])<.0002
                    null=powers(n,K,r,DELTA,alpha,256)
                    assert abs(null[0]-alpha)<1e-7 and null[1]<=alpha+1e-7
                    grid.append(dict(n=n,known=q[0],unknown=q[1],boundary_unknown=null[1]))
                    if min(q)>=.9: break
                for target in (.8,.9):
                    rows.append(dict(d=d,K=K,alpha=alpha,gap=gap,target=target,**{m:next((x['n'] for x in grid if x[m]>=target),None) for m in ('known','unknown')}))
                grids.append(dict(d=d,alpha=alpha,gap=gap,grid=grid))
    # Independent Monte Carlo check of the unknown-variance probability formula.
    rng=np.random.default_rng(20261207); mc=[]
    for d,n,gap,alpha in [(4,256,0.,.05),(4,1024,.025,.01),(6,2048,.04,.05),(8,4096,.025,.01),(4,512,DELTA,.05),(6,2048,DELTA,.01)]:
        K,r=2**d,d+1; nu,df=K-r,n-K; R=100000
        W=rng.chisquare(df,R); T=rng.noncentral_chisquare(nu,n*gap/SIGMA2,R)
        crit=ncf.ppf(alpha/2,nu,df,n*DELTA/SIGMA2*chi2.ppf(alpha/2,df)/W)
        observed=float(np.mean(T<=crit*nu*W/df)); expected=powers(n,K,r,gap,alpha,256)[1]
        se=np.sqrt(expected*(1-expected)/R)
        assert abs(observed-expected)<5*se+1/R
        mc.append(dict(d=d,n=n,gap=gap,alpha=alpha,expected=expected,observed=observed,R=R))
    return dict(scipy=scipy.__version__,numpy=np.__version__,delta=DELTA,sigma2=SIGMA2,grid='n=K*2^j, j=1..10',max_quadrature_difference=max_quad,rows=rows,grids=grids,monte_carlo=mc)

if __name__=='__main__': print(json.dumps(run(),indent=2))

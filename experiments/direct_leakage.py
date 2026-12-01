"""Prospective fixed-design witness test; no real data or reopened pilot gate."""
import json
import numpy as np
from scipy.stats import t, nct


def run():
    rng = np.random.default_rng(20261208)
    rows, checks = [], 0
    sigma2, alpha, eps, rho = .6, .05, .1, .5
    for d in (3, 4, 6, 8):
        K = 2**d
        X = 2*((np.arange(K)[:, None] >> np.arange(d)) & 1)-1
        parity = X.prod(axis=1)
        p = (1+rho*parity)/K
        s = np.sqrt(p)
        Q = np.linalg.qr(s[:, None]*np.column_stack((np.ones(K), X)))[0]
        P = Q@Q.T
        T = []
        for j in (0, 1):
            a = np.delete(X, j, axis=1)
            g = np.all(a[:, None, :] == a[None, :, :], axis=2)
            T.append(g*s[:, None]*s[None, :]/(g@p)[:, None])
        A = 2*(T[1]-T[0])
        w = s*(X[:, 1:].prod(axis=1)-rho*X[:, 0])/np.sqrt(1-rho*rho)
        assert np.linalg.norm(P@w)<1e-10 and abs(w@w-1)<1e-10
        b = A@w
        for name, m in [('additive', X[:, 0]), ('null', X[:, 2]), ('other_direction', X[:, 1]), ('misspecified', X[:, 0]+X[:, 1:].prod(axis=1))]:
            z = s*m; v = A@z; G = np.linalg.norm(z-P@z)**2
            theta = b@z; R = np.linalg.norm(v); a = np.linalg.norm(P@v)
            D = np.sqrt(eps+G)*R-np.sqrt(eps)*a
            lower = np.sqrt(eps)*theta**2/(2*R) if R>1e-12 else 0.
            assert D+1e-10>=lower and abs(theta)<=np.linalg.norm(v-P@v)+1e-10
            if name=='additive': assert abs(G)<1e-10 and abs(theta+2*rho*np.sqrt(1-rho*rho))<1e-10
            if name=='null': assert R<1e-10 and abs(theta)<1e-10
            if name=='other_direction': assert D>0 and abs(theta)<1e-10
            checks+=1
            for mult in (1, 2, 4, 8):
                n=2*K*mult; df=n-K
                nc=theta*np.sqrt(n/(sigma2*(b@b)))
                crit=t.ppf(1-alpha/2,df)
                power=nct.cdf(-crit,df,nc)+nct.sf(crit,df,nc)
                # Exact t pivot simulation; does not generate fitted models or estimate the design law.
                Rmc=20000
                piv=(rng.normal(size=Rmc)+nc)/np.sqrt(rng.chisquare(df,Rmc)/df)
                rate=np.mean(np.abs(piv)>crit)
                assert abs(rate-power)<5*np.sqrt(power*(1-power)/Rmc)+1/Rmc+1e-12
                rows.append(dict(d=d,n=n,case=name,G=G,theta=theta,halfwidth_deficit=D,witness_lower=lower,power=power,mc=rate))
    return dict(seed=20261208,replicates_per_cell=20000,checks=checks,rows=rows)

if __name__=='__main__': print(json.dumps(run(),indent=2))

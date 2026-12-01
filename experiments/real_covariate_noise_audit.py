"""Post-hoc fixed-design noise audit; does not reopen the v4.2 gate."""
import json
import numpy as np
from scipy.stats import chi2, f, ncf
from scipy.optimize import brentq
from sklearn.datasets import load_diabetes
from sklearn.model_selection import KFold
from real_covariate_pilot import FEATURES, ADD, ids, means


def run():
    data=load_diabetes(); X=data.data[:,[data.feature_names.index(x) for x in FEATURES]]; Y=data.target
    rng=np.random.default_rng(20261206); R=10000; rows=[]
    for fold,(tr,te) in enumerate(KFold(5,shuffle=True,random_state=20261205).split(X),1):
        med=np.median(X[tr],axis=0); train=ids(np.where(X[tr]>med,1.,-1.)); test=ids(np.where(X[te]>med,1.,-1.))
        y=(Y-Y[tr].mean())/Y[tr].std(); n=len(te); counts=np.bincount(test,minlength=16); assert np.all(counts>0)
        w=np.sqrt(counts/n); Q=np.linalg.qr(w[:,None]*ADD)[0]; H=np.eye(16)-Q@Q.T; d=16-Q.shape[1]; df=n-16
        mu=means(test,y[te]); gap=float(np.linalg.norm(H@(w*mu))**2)
        pure=float(np.sum((y[te]-mu[test])**2)); sig=pure/df; bias=d*sig/n; F=(n*gap/d)/sig
        assert np.allclose(H@H,H) and np.isclose(np.trace(H),d)
        # Conditional Gaussian/homoskedastic model only. Split 0.05 familywise over five folds and two upper bounds.
        alpha=.05/10; su=pure/chi2.ppf(alpha,df)
        fun=lambda lam:ncf.cdf(F,d,df,lam)-alpha
        hi=1.
        while fun(hi)>0: hi*=2
        lu=brentq(fun,0,hi) if fun(0)>0 else 0.
        gu=su*lu/n
        # Fixed empirical design, truly additive mean and training-estimated noise scale.
        beta=np.linalg.lstsq(ADD[train],y[tr],rcond=None)[0]; truth=ADD@beta
        s0=float(np.sum((y[tr]-truth[train])**2)/(len(tr)-5))
        assert np.linalg.norm(H@(w*truth))<1e-10
        # Generate independent normal cell-mean noise exactly for the fixed design.
        z=rng.normal(size=(R,16))*np.sqrt(s0/n)
        g=np.sum((z@H)**2,axis=1)
        # Rademacher individual noise is a non-Gaussian check of the expectation identity.
        e=rng.choice([-1.,1.],size=(R,n))*np.sqrt(s0)
        Z=np.eye(16)[test]/np.sqrt(n*counts)
        gr=np.sum(((e@Z)@H)**2,axis=1)
        assert abs(g.mean()-d*s0/n)<5*g.std(ddof=1)/np.sqrt(R)
        assert abs(gr.mean()-d*s0/n)<5*gr.std(ddof=1)/np.sqrt(R)
        rows.append(dict(fold=fold,n=n,df_gap=d,df_noise=df,raw_gap=gap,pure_variance=sig,estimated_noise_bias=bias,untruncated_corrected_gap=gap-bias,lack_of_fit_p=float(f.sf(F,d,df)),gaussian_familywise_upper=gu,simulation_variance=s0,gaussian_expected_gap=d*s0/n,gaussian_mean_gap=float(g.mean()),gaussian_fail_rate=float(np.mean(g>.05)),gaussian_exact_fail_rate=float(chi2.sf(n*.05/s0,d)),rademacher_mean_gap=float(gr.mean()),rademacher_fail_rate=float(np.mean(gr>.05))))
    return dict(seed=20261206,repetitions_per_fold_per_law=R,rows=rows)

if __name__=='__main__': print(json.dumps(run(),indent=2))

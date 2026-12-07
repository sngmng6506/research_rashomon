"""PRM-2 locked held-out audit (protocol: research/PRM2_PROTOCOL.md).

Run: OPENBLAS_NUM_THREADS=1 python3 experiments/prm2_heldout_audit.py [--check] > experiments/results/prm2_heldout.json
Requires scikit-learn, ISLP, statsmodels, numpy, pandas (datasets ship inside the packages).
"""
import json, sys, hashlib
import numpy as np
import pandas as pd

TAU = 1e-10
EPS = [.01, .05, .10]
SPLITS = range(10)
RAND_DRAWS = 200


def load(name):
    if name == "diabetes":
        from sklearn.datasets import load_diabetes
        X, y = load_diabetes(return_X_y=True, as_frame=True)
        return X.astype(float), y.astype(float)
    if name in ("fair", "randhie"):
        import statsmodels.api as sm
        d = getattr(sm.datasets, name).load_pandas().data.dropna()
        t = {"fair": "affairs", "randhie": "mdvis"}[name]
        return d.drop(columns=t).astype(float), d[t].astype(float)
    from ISLP import load_data
    d = load_data({"boston": "Boston", "auto": "Auto", "carseats": "Carseats", "credit": "Credit"}[name]).dropna()
    if name == "boston":
        t = "medv"
    elif name == "auto":
        t = "mpg"; d = d.copy(); d["origin"] = d["origin"].astype("category")
    elif name == "carseats":
        t = "Sales"
    else:
        t = "Balance"; d = d.drop(columns="ID")
    y = d[t].astype(float); X = pd.get_dummies(d.drop(columns=t), drop_first=True)
    return X.astype(float), y


def model_reliance(beta, X, y):
    """Exact all-ordered-pair-swap e_switch - e_orig for linear predictor X@beta."""
    n = len(y); r = y - X @ beta
    S = X.sum(0); xc = X - X.mean(0)
    d2 = 2.0 * (xc ** 2).sum(0) / (n - 1)
    cross = (S * r.sum() - n * (r @ X)) / (n * (n - 1))
    return beta ** 2 * d2 - 2.0 * beta * cross


def brute_reliance(beta, X, y):
    n, p = X.shape; base = np.mean((y - X @ beta) ** 2); out = np.zeros(p)
    for j in range(p):
        acc = 0.0
        for i in range(n):
            for k in range(n):
                if i == k: continue
                x = X[i].copy(); x[j] = X[k, j]; acc += (y[i] - x @ beta) ** 2
        out[j] = acc / (n * (n - 1)) - base
    return out


def pareto_mask(L, k):
    """Nondominated in (L, k), both minimised."""
    keep = np.zeros(len(L), bool); best_prev = np.inf
    for c in np.unique(k):
        idx = np.where(k == c)[0]; m = L[idx].min()
        if m < best_prev:
            keep[idx[L[idx] == m]] = True; best_prev = m
    return keep


def consensus(D):
    """D: (m,p,p) contrasts I_i-I_j for selected models -> strict claim mask."""
    return D.min(0) > TAU


def run_split(X, y, seed, ds_index):
    rng = np.random.default_rng(seed)
    n, p = X.shape; perm = rng.permutation(n); h = n // 2
    tr, au = perm[:h], perm[h:]
    mu, sd = X[tr].mean(0), X[tr].std(0); sd[sd == 0] = 1
    Xt, Xa = (X[tr] - mu) / sd, (X[au] - mu) / sd
    ym, ys = y[tr].mean(), y[tr].std()
    yt, ya = (y[tr] - ym) / ys, (y[au] - ym) / ys
    M = 1 << p; B = np.zeros((M, p)); k = np.zeros(M, int)
    for mask in range(1, M):
        ix = [j for j in range(p) if mask >> j & 1]; k[mask] = len(ix)
        B[mask, ix] = np.linalg.lstsq(Xt[:, ix], yt, rcond=None)[0]
    L = np.mean((ya[None, :] - B @ Xa.T) ** 2, axis=1)
    I = np.array([model_reliance(b, Xa, ya) for b in B])
    assert np.all(I[k == 0] == 0)
    out = []
    for eps in EPS:
        R = np.where(L <= L.min() * (1 + eps))[0]
        IR = I[R]; D = IR[:, :, None] - IR[:, None, :]
        reversible = D.min(0) < -TAU
        par = pareto_mask(L[R], k[R]); sel = np.where(par)[0]
        assert L.argmin() in R[sel]
        m = len(sel)

        def stats(idx):
            c = consensus(D[idx]); return int(c.sum()), int((c & reversible).sum())
        pc, pf = stats(sel)
        topk = np.argsort(L[R], kind="stable")[:m]; tc, tf = stats(topk)
        rr = np.random.default_rng(10_000 * ds_index + 100 * seed + int(eps * 100))
        fr, nclaim = [], []
        for _ in range(RAND_DRAWS):
            c, f = stats(rr.choice(len(R), m, replace=False)); nclaim.append(c)
            if c: fr.append(f / c)
        out.append(dict(eps=eps, R=len(R), k=m, pareto_card=sorted(k[R][sel].tolist()),
                        pareto=[pc, pf], topk=[tc, tf],
                        random_mean_fcr=float(np.mean(fr)) if fr else None,
                        random_frac_with_claims=float(np.mean(np.array(nclaim) > 0)),
                        same_topk_as_pareto=bool(set(topk) == set(sel))))
    return out


def check():
    rng = np.random.default_rng(7)
    for _ in range(20):
        X = rng.normal(size=(7, 3)); y = rng.normal(size=7); b = rng.normal(size=3)
        assert np.allclose(model_reliance(b, X, y), brute_reliance(b, X, y), atol=1e-12)
    L = np.array([3., 1., 2., 1., .5]); k = np.array([0, 1, 1, 2, 3])
    assert pareto_mask(L, k).tolist() == [True, True, False, False, True]
    print("checks passed: 20 brute-force reliance comparisons, pareto fixture", file=sys.stderr)


if __name__ == "__main__":
    check()
    if "--check" in sys.argv: sys.exit(0)
    res = {}
    for di, name in enumerate(["diabetes", "boston", "auto", "carseats", "credit", "fair", "randhie"]):
        Xd, yd = load(name)
        h = hashlib.sha256(pd.concat([Xd, yd], axis=1).to_csv(index=False).encode()).hexdigest()
        res[name] = dict(n=len(yd), p=Xd.shape[1], columns=list(Xd.columns), sha256=h,
                         splits=[run_split(Xd.to_numpy(), yd.to_numpy(), s, di) for s in SPLITS])
        print(name, "done", file=sys.stderr)
    json.dump(res, sys.stdout, indent=1)

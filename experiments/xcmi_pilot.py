"""XCMI-1 pilot: CMI bound on the explanation (LOCO importance) generalization gap.

Protocol: research/XCMI_PROTOCOL.md (locked).
Usage:
  python experiments/xcmi_pilot.py run S1      # one dataset -> results/xcmi/raw_S1.npz
  python experiments/xcmi_pilot.py analyze     # all raw files -> results/xcmi/xcmi_pilot.json
"""
import json
import os
import sys

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

OUT = "results/xcmi"
N_DRAWS = 40
N_ENS = 5
HGB = dict(max_iter=200, max_leaf_nodes=15, learning_rate=0.1,
           early_stopping=False, max_features=0.7)
FAMILIES = ["A1", "A2", "A3"]


# ---------------------------------------------------------------- populations
def make_population(name, rng):
    """Return (sampler(m, rng) -> (X, y), n, B)."""
    if name in ("S1", "S2", "S3"):
        p = 6

        def gen(m, r):
            X = r.standard_normal((m, p))
            if name == "S1":
                X[:, 2] = 0.9 * X[:, 1] + np.sqrt(1 - 0.81) * X[:, 2]
                y = X[:, 0] + 0.5 * X[:, 1] + 0.5 * X[:, 2] + r.standard_normal(m)
            elif name == "S2":
                y = np.sin(2 * X[:, 0]) + X[:, 1] * X[:, 2] + r.standard_normal(m)
            else:
                y = r.standard_normal(m)
            return X, y

        Xb, yb = gen(200_000, np.random.default_rng(12345))
        mu, sd = yb.mean(), yb.std()
        B = float(np.quantile(((yb - mu) / sd) ** 2, 0.99))

        def sampler(m, r):
            X, y = gen(m, r)
            return X, (y - mu) / sd

        return sampler, 500, B

    if name == "R1":
        from sklearn.datasets import load_diabetes
        X, y = load_diabetes(return_X_y=True)
        n = 200
    elif name == "R2":
        from ISLP import load_data
        d = load_data("Bikeshare")
        idx = np.random.default_rng(2024).choice(len(d), 2000, replace=False)
        d = d.iloc[idx]
        cols = ["hr", "mnth", "weekday", "workingday", "temp", "atemp", "hum", "windspeed"]
        X = np.column_stack([d[c].cat.codes.values if str(d[c].dtype) == "category"
                             else d[c].values for c in cols]).astype(float)
        y = np.log1p(d["bikers"].values.astype(float))
        n = 500
    else:
        raise ValueError(name)
    y = (y - y.mean()) / y.std()
    B = float(np.quantile(y ** 2, 0.99))

    def sampler(m, r):
        i = r.integers(0, len(y), m)
        return X[i], y[i]

    return sampler, n, B


# ---------------------------------------------------------------- models
def fit_predict(Xtr, ytr, Xev_list, family, seed):
    """Fit a family on (Xtr, ytr); return predictions on each array in Xev_list."""
    preds = [np.zeros(len(X)) for X in Xev_list]
    if family == "A1":
        reps = [(None, seed)]
    elif family == "A2":
        reps = [(None, seed * 100 + j) for j in range(N_ENS)]
    else:  # A3 bagging
        r = np.random.default_rng(seed)
        reps = [(r.integers(0, len(ytr), len(ytr)), seed * 100 + j) for j in range(N_ENS)]
    for boot, s in reps:
        Xb, yb = (Xtr, ytr) if boot is None else (Xtr[boot], ytr[boot])
        m = HistGradientBoostingRegressor(random_state=s, **HGB).fit(Xb, yb)
        for t, X in enumerate(Xev_list):
            preds[t] += m.predict(X) / len(reps)
    return preds


def run(name):
    rng = np.random.default_rng(abs(hash(name)) % (2 ** 32) if False else
                                {"S1": 1, "S2": 2, "S3": 3, "R1": 4, "R2": 5}[name])
    sampler, n, B = make_population(name, rng)
    loss = lambda y, yhat: np.minimum((y - yhat) ** 2, B)
    out = {}
    for fam in FAMILIES:
        out[fam] = dict(delta=[], u=[], gap=[], imp_tr=[], imp_te=[])
    for d in range(N_DRAWS):
        X, y = sampler(2 * n, rng)
        X0, X1, y0, y1 = X[:n], X[n:], y[:n], y[n:]
        U = rng.integers(0, 2, n)
        Xtr = np.where(U[:, None] == 1, X1, X0)
        ytr = np.where(U == 1, y1, y0)
        p = X.shape[1]
        for fam in FAMILIES:
            seed = 1000 * d + FAMILIES.index(fam)
            f0, f1 = fit_predict(Xtr, ytr, [X0, X1], fam, seed)
            l0, l1 = loss(y0, f0), loss(y1, f1)
            phi0, phi1 = np.zeros((n, p)), np.zeros((n, p))
            for k in range(p):
                keep = [j for j in range(p) if j != k]
                g0, g1 = fit_predict(Xtr[:, keep], ytr, [X0[:, keep], X1[:, keep]], fam, seed + 7 * (k + 1))
                phi0[:, k] = loss(y0, g0) - l0
                phi1[:, k] = loss(y1, g1) - l1
            delta = phi1 - phi0
            phi_tr = np.where(U[:, None] == 1, phi1, phi0)
            phi_te = np.where(U[:, None] == 1, phi0, phi1)
            o = out[fam]
            o["delta"].append(delta)
            o["u"].append(U.copy())
            o["gap"].append(phi_te.mean(0) - phi_tr.mean(0))
            o["imp_tr"].append(phi_tr.mean(0))
            o["imp_te"].append(phi_te.mean(0))
        print(name, "draw", d + 1, "/", N_DRAWS, flush=True)
    os.makedirs(OUT, exist_ok=True)
    arrays = {f"{fam}_{key}": np.array(v) for fam, o in out.items() for key, v in o.items()}
    np.savez_compressed(f"{OUT}/raw_{name}.npz", B=B, n=n, **arrays)


# ---------------------------------------------------------------- MI estimator
def mi_binned(delta, u, bins=16):
    """Plug-in MI (nats) between continuous delta (quantile-binned) and binary u,
    Miller-Madow corrected, floored at 0."""
    delta = np.asarray(delta).ravel()
    u = np.asarray(u).ravel().astype(int)
    edges = np.unique(np.quantile(delta, np.linspace(0, 1, bins + 1)[1:-1]))
    b = np.searchsorted(edges, delta, side="right")
    N = len(delta)
    joint = np.zeros((b.max() + 1, 2))
    np.add.at(joint, (b, u), 1)

    def H(c):
        c = c[c > 0]
        q = c / c.sum()
        return -(q * np.log(q)).sum(), len(c)

    Hb, mb = H(joint.sum(1))
    Hu, mu = H(joint.sum(0))
    Hj, mj = H(joint.ravel())
    corr = ((mb - 1) + (mu - 1) - (mj - 1)) / (2 * N)
    return max(0.0, Hb + Hu - Hj + corr)


def kendall(a, b):
    from scipy.stats import kendalltau
    return float(kendalltau(a, b).statistic)


def analyze():
    rng = np.random.default_rng(0)
    res = {"cells": [], "checks": {}}
    # known-answer check
    ka = []
    for c in [0.0, 0.05, 0.1, 0.3, 1.0]:
        u = rng.integers(0, 2, 20000)
        ka.append(mi_binned(c * (2 * u - 1) + rng.standard_normal(20000), u))
    res["checks"]["known_answer_mi"] = dict(c=[0, 0.05, 0.1, 0.3, 1.0], mi=ka,
                                            monotone=bool(np.all(np.diff(ka) >= 0)))
    null_max = 0.0
    for name in ["S1", "S2", "S3", "R1", "R2"]:
        path = f"{OUT}/raw_{name}.npz"
        if not os.path.exists(path):
            continue
        z = np.load(path)
        B = float(z["B"])
        M = 2 * B
        for fam in FAMILIES:
            delta, u, gap = z[f"{fam}_delta"], z[f"{fam}_u"], z[f"{fam}_gap"]
            D, n, p = delta.shape
            tau = [kendall(a, b) for a, b in zip(z[f"{fam}_imp_tr"], z[f"{fam}_imp_te"])]
            for k in range(p):
                dk = delta[:, :, k]
                mi = mi_binned(dk, u)
                g = gap[:, k]
                gm, se = g.mean(), g.std(ddof=1) / np.sqrt(D)
                boots_mi, boots_g = [], []
                for _ in range(200):
                    s = rng.integers(0, D, D)
                    boots_mi.append(mi_binned(dk[s], u[s]))
                    boots_g.append(g[s].mean())
                mi_hi = float(np.quantile(boots_mi, 0.975))
                perm = np.array([rng.permutation(row) for row in u])
                null_max = max(null_max, mi_binned(dk, perm))
                Mhat = float(np.quantile(np.abs(dk), 0.999))
                bound = M * np.sqrt(2 * mi)
                bound_hi = M * np.sqrt(2 * mi_hi)
                gap_lo = max(0.0, abs(gm) - 1.96 * se)
                res["cells"].append(dict(
                    dataset=name, family=fam, feature=k, B=B,
                    gap=float(gm), gap_se=float(se), mi=float(mi), mi_hi=mi_hi,
                    bound=float(bound), bound_hi=float(bound_hi),
                    bound_mhat=float(Mhat * np.sqrt(2 * mi)), Mhat=Mhat,
                    qualifies=bool(abs(gm) > 2 * se),
                    valid=bool(bound_hi >= gap_lo),
                    mean_imp_tr=float(z[f"{fam}_imp_tr"][:, k].mean()),
                    mean_imp_te=float(z[f"{fam}_imp_te"][:, k].mean()),
                    kendall_tr_te_mean=float(np.nanmean(tau))))
    res["checks"]["null_perm_mi_max"] = null_max
    cells = res["cells"]
    q = [c for c in cells if c["qualifies"]]
    ratios = [c["bound"] / abs(c["gap"]) for c in q]
    ratios_mhat = [c["bound_mhat"] / abs(c["gap"]) for c in q]
    gate = dict(n_cells=len(cells), n_qualifying=len(q),
                median_ratio=float(np.median(ratios)) if q else None,
                median_ratio_mhat=float(np.median(ratios_mhat)) if q else None,
                n_validity_violations=int(sum(not c["valid"] for c in cells)))
    if len(q) < 5:
        gate["verdict"] = "INCONCLUSIVE"
    else:
        gate["verdict"] = "PASS" if gate["median_ratio"] <= 10 else "KILL"
    # H3: A3 vs A1 (paired over dataset x feature)
    h3 = {}
    for fam in ["A2", "A3"]:
        pairs = [(a, b) for a in cells if a["family"] == "A1"
                 for b in cells if b["family"] == fam and b["dataset"] == a["dataset"]
                 and b["feature"] == a["feature"]]
        h3[fam] = dict(frac_mi_lower=float(np.mean([b["mi"] < a["mi"] for a, b in pairs])),
                       frac_absgap_lower=float(np.mean([abs(b["gap"]) < abs(a["gap"]) for a, b in pairs])),
                       median_mi_ratio=float(np.median([(b["mi"] + 1e-9) / (a["mi"] + 1e-9) for a, b in pairs])))
    res["gate"], res["H3"] = gate, h3
    with open(f"{OUT}/xcmi_pilot.json", "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(dict(checks=res["checks"], gate=gate, H3=h3), indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2])
    else:
        analyze()

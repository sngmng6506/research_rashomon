"""SM-3 real-data test of SM-H1 (protocol + pre-run amendment: research/STRUCTURAL_MULTIPLICITY.md).

Per-dataset jobs, then the gate:
  OMP_NUM_THREADS=1 python3 experiments/sm3_realdata.py NAME > experiments/results/sm3/NAME.json
  python3 experiments/sm3_realdata.py --gate
"""
import json, sys, itertools, warnings
import numpy as np
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

sys.path.insert(0, "experiments")
warnings.filterwarnings("ignore")
import prm2_heldout_audit as p2
import prm3_leaderboard_audit as p3

NAMES = ["diabetes", "boston", "auto", "carseats", "credit", "fair", "randhie",
         "Computers", "Housing", "Clothing", "Somerville", "Diamond", "Hdma", "Pima.te", "biopsy"]
SEEDS = [0, 1, 2]; FRACS = [.25, .5, 1.0]; NRAND = 40; CAP = 4000; EPS_FRAC = .02


def load(name):
    if name in p3.SPEC:
        X, y, kind = p3.load(name)
    else:
        X, y = p2.load(name); kind = "reg"
    return X.to_numpy(float), y.to_numpy(float), kind, list(X.columns)


def fit_predict(kind, Xt, yt, Xa_list):
    if Xt.shape[1] == 0:
        c = yt.mean(); return [np.full(len(X), c) for X in Xa_list]
    if kind == "reg":
        m = HistGradientBoostingRegressor(learning_rate=.1, max_leaf_nodes=15, max_iter=150, early_stopping=False, random_state=0)
        m.fit(Xt, yt); return [m.predict(X) for X in Xa_list]
    if len(np.unique(yt)) < 2:
        c = yt.mean(); return [np.full(len(X), c) for X in Xa_list]
    m = HistGradientBoostingClassifier(learning_rate=.1, max_leaf_nodes=15, max_iter=150, early_stopping=False, random_state=0)
    m.fit(Xt, yt); return [m.predict_proba(X)[:, 1] for X in Xa_list]


def run_seed(X, y, kind, seed):
    rng = np.random.default_rng(seed)
    if len(y) > CAP:
        keep = rng.choice(len(y), CAP, replace=False); X, y = X[keep], y[keep]
    n, p = X.shape; idx = rng.permutation(n); pool, au = idx[: n // 2], idx[n // 2:]
    if kind == "reg":
        mu, sd = y[pool].mean(), y[pool].std(); y = (y - mu) / sd
    Xa, ya = X[au], y[au]
    perms = [[rng.permutation(len(au)) for _ in range(3)] for _ in range(p)]
    allf = tuple(range(p))
    subsets = {allf}
    subsets |= {tuple(j for j in allf if j != i) for i in allf}
    subsets |= {tuple(j for j in allf if j not in (a, b)) for a, b in itertools.combinations(allf, 2)}
    while len(subsets) < 1 + p + p * (p - 1) // 2 + NRAND:
        k = int(rng.integers(1, p + 1)); subsets.add(tuple(sorted(rng.choice(p, k, replace=False).tolist())))
    subsets = sorted(subsets, key=lambda s: (-len(s), s))
    const_loss = np.mean((ya - (y[pool].mean())) ** 2)
    eps = EPS_FRAC * const_loss
    rho = np.abs(spearmanr(X[pool]).statistic)
    out = dict(n=int(n), p=int(p), eps=float(eps), rho=np.nan_to_num(rho).tolist(), fracs={})
    sub_order = rng.permutation(len(pool))
    for frac in FRACS:
        tr = pool[sub_order[: int(round(frac * len(pool)))]]
        L, I, used = [], [], []
        for s in subsets:
            s = list(s)
            Xps = [Xa[:, s]]
            for j in s:
                for pm in perms[j]:
                    Xp = Xa.copy(); Xp[:, j] = Xa[pm, j]; Xps.append(Xp[:, s])
            preds = fit_predict(kind, X[tr][:, s], y[tr], Xps)
            base = np.mean((preds[0] - ya) ** 2); imp = np.zeros(p); k = 1
            for j in s:
                for _ in range(3):
                    imp[j] += np.mean((preds[k] - ya) ** 2) - base; k += 1
                imp[j] /= 3
            L.append(base); I.append(imp); used.append(set(s))
        L = np.array(L); I = np.array(I); R = L <= L.min() + eps
        D = I[R][:, :, None] - I[R][:, None, :]
        cons = D.min(0) > 0
        incomparable = [[bool(not cons[a, b] and not cons[b, a]) for b in range(p)] for a in range(p)]
        rec = dict(R=int(R.sum()), incomparable=incomparable)
        if frac == 1.0:
            Lmin = L.min()
            U = lambda S: float(min(l for l, u in zip(L, used) if not (u & S)) - Lmin)
            rec["U1"] = [U({i}) for i in range(p)]
            rec["U2"] = [[U({a, b}) if a != b else None for b in range(p)] for a in range(p)]
        out["fracs"][str(frac)] = rec
    return out


def gate():
    res = {}
    for name in NAMES:
        d = json.load(open(f"experiments/results/sm3/{name}.json"))
        lab, s_sm, s_rho, b_sm, b_rho = [], [], [], [], []
        for sd in d["seeds"]:
            p, eps = sd["p"], sd["eps"]; f0, f1 = sd["fracs"]["0.25"], sd["fracs"]["1.0"]
            for a, b in itertools.combinations(range(p), 2):
                if not f0["incomparable"][a][b]:
                    continue
                lab.append(int(f1["incomparable"][a][b]))
                u1, u2, u12 = f1["U1"][a], f1["U1"][b], f1["U2"][a][b]
                s_sm.append(-(max(u1, u2) - eps)); b_sm.append(int(u1 <= eps and u2 <= eps and u12 > eps))
                s_rho.append(sd["rho"][a][b]); b_rho.append(int(sd["rho"][a][b] > .5))
        row = dict(pairs_incomparable_at_25=len(lab), persistent=int(sum(lab)))
        if len(lab) >= 5 and 0 < sum(lab) < len(lab):
            row.update(eligible=True, auc_sm1=roc_auc_score(lab, s_sm), auc_corr=roc_auc_score(lab, s_rho))
            row["diff"] = row["auc_sm1"] - row["auc_corr"]
            lab_a = np.array(lab)
            for nm, bb in [("binary_sm1", b_sm), ("binary_corr", b_rho)]:
                bb = np.array(bb); row[nm + "_accuracy"] = float(np.mean(bb == lab_a))
        else:
            row["eligible"] = False
        res[name] = row
    el = [r for r in res.values() if r["eligible"]]
    wins = sum(r["diff"] >= .05 for r in el)
    res["gate"] = dict(eligible=len(el), wins=wins, frac_wins=wins / len(el) if el else None,
                       passed=bool(len(el) >= 6 and wins >= .7 * len(el)),
                       median_auc_sm1=float(np.median([r["auc_sm1"] for r in el])) if el else None,
                       median_auc_corr=float(np.median([r["auc_corr"] for r in el])) if el else None)
    json.dump(res, open("experiments/results/sm3_gate.json", "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    if sys.argv[1] == "--gate":
        gate()
    else:
        X, y, kind, cols = load(sys.argv[1])
        seeds = []
        for s in SEEDS:
            seeds.append(run_seed(X, y, kind, s)); print(sys.argv[1], "seed", s, "done", file=sys.stderr, flush=True)
        json.dump(dict(name=sys.argv[1], kind=kind, columns=cols, seeds=seeds), sys.stdout)

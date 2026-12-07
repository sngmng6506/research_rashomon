"""SM-3b corrected real-data test of SM-H1 (protocol: research/STRUCTURAL_MULTIPLICITY.md, SM-3b).

Per-dataset jobs, then the gate:
  OMP_NUM_THREADS=1 python3 experiments/sm3b_realdata.py NAME > experiments/results/sm3b/NAME.json
  python3 experiments/sm3b_realdata.py --gate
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


def stage(X, y, kind, tr, au, subsets, perms, p, rng_unused=None):
    Xa, ya = X[au], y[au]
    L, I, used = [], [], []
    for s in subsets:
        s = list(s); Xps = [Xa[:, s]]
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
    L = np.array(L); I = np.array(I)
    eps = EPS_FRAC * np.mean((ya - y[tr].mean()) ** 2)
    R = L <= L.min() + eps
    D = I[R][:, :, None] - I[R][:, None, :]
    cons = D.min(0) > 0
    inc = [[bool(not cons[a, b] and not cons[b, a]) for b in range(p)] for a in range(p)]
    pos = (D > 0).mean(0); neg = (D < 0).mean(0)
    minority = np.minimum(pos, neg)
    Lmin = L.min()
    U = [float(min(l for l, u in zip(L, used) if not (u & {i})) - Lmin) for i in range(p)]
    return dict(eps=float(eps), R=int(R.sum()), incomparable=inc, minority=minority.tolist(), U1=U)


def run_seed(X, y, kind, seed):
    rng = np.random.default_rng(seed)
    if len(y) > CAP:
        keep = rng.choice(len(y), CAP, replace=False); X, y = X[keep], y[keep]
    n, p = X.shape; idx = rng.permutation(n); h = n // 2
    pool, rest = idx[:h], idx[h:]; a1, a2 = rest[: len(rest) // 2], rest[len(rest) // 2:]
    if kind == "reg":
        mu, sd = y[pool].mean(), y[pool].std(); y = (y - mu) / sd
    allf = tuple(range(p))
    subsets = {allf}
    subsets |= {tuple(j for j in allf if j != i) for i in allf}
    subsets |= {tuple(j for j in allf if j not in (a, b)) for a, b in itertools.combinations(allf, 2)}
    while len(subsets) < 1 + p + p * (p - 1) // 2 + NRAND:
        k = int(rng.integers(1, p + 1)); subsets.add(tuple(sorted(rng.choice(p, k, replace=False).tolist())))
    subsets = sorted(subsets, key=lambda s: (-len(s), s))
    small_tr = pool[rng.permutation(len(pool))[: int(round(.25 * len(pool)))]]
    perms1 = [[rng.permutation(len(a1)) for _ in range(3)] for _ in range(p)]
    perms2 = [[rng.permutation(len(a2)) for _ in range(3)] for _ in range(p)]
    rho = np.nan_to_num(np.abs(spearmanr(X[small_tr]).statistic)).tolist()
    return dict(n=int(n), p=int(p), rho_small=rho,
                small=stage(X, y, kind, small_tr, a1, subsets, perms1, p),
                large=stage(X, y, kind, pool, a2, subsets, perms2, p))


def gate():
    res = {}
    for name in NAMES:
        d = json.load(open(f"experiments/results/sm3b/{name}.json"))
        lab, s_sm, s_rho, s_min = [], [], [], []
        for sd in d["seeds"]:
            p, sm, lg = sd["p"], sd["small"], sd["large"]
            for a, b in itertools.combinations(range(p), 2):
                if not sm["incomparable"][a][b]:
                    continue
                lab.append(int(lg["incomparable"][a][b]))
                s_sm.append(-max(sm["U1"][a], sm["U1"][b])); s_rho.append(sd["rho_small"][a][b]); s_min.append(sm["minority"][a][b])
        row = dict(cases=len(lab), persistent=int(sum(lab)))
        if len(lab) >= 5 and 0 < sum(lab) < len(lab):
            row.update(eligible=True, auc_sm1=roc_auc_score(lab, s_sm), auc_corr=roc_auc_score(lab, s_rho), auc_minority=roc_auc_score(lab, s_min))
            row["diff_vs_best_baseline"] = row["auc_sm1"] - max(row["auc_corr"], row["auc_minority"])
        else:
            row["eligible"] = False
        res[name] = row
    el = [r for r in res.values() if r["eligible"]]
    wins = sum(r["diff_vs_best_baseline"] >= .05 for r in el)
    med = lambda k: float(np.median([r[k] for r in el])) if el else None
    res["gate"] = dict(eligible=len(el), wins=wins, passed=bool(len(el) >= 6 and wins >= .7 * len(el)),
                       median_auc_sm1=med("auc_sm1"), median_auc_corr=med("auc_corr"), median_auc_minority=med("auc_minority"))
    json.dump(res, open("experiments/results/sm3b_gate.json", "w"), indent=1, default=float)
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

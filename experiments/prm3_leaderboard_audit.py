"""PRM-3 locked audit (protocol: research/PRM3_PROTOCOL.md).

Run (one job per dataset x family, then merge):
  for n in Computers Housing Clothing Somerville Diamond Hdma Pima.te biopsy; do for f in F1 F2; do
    OPENBLAS_NUM_THREADS=1 python3 experiments/prm3_leaderboard_audit.py $n $f > experiments/results/prm3/${n}_$f.json; done; done
  python3 experiments/prm3_leaderboard_audit.py --merge
Requires numpy, pandas, scipy, scikit-learn, pydataset 0.2.0 (R tables bundled with the package).
"""
import json, sys, hashlib, warnings
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier, \
    RandomForestRegressor, RandomForestClassifier, ExtraTreesRegressor, ExtraTreesClassifier

warnings.filterwarnings("ignore")
TAU = 1e-10; EPS = [.05, .10]; KS = [5, 10]; SPLITS = range(5); NPERM = 3; DRAWS = 200
SPEC = {  # name: (target, kind, drop)
    "Computers": ("price", "reg", []), "Housing": ("price", "reg", []), "Clothing": ("tsales", "reg", ["sales"]),
    "Somerville": ("visits", "reg", []), "Diamond": ("price", "reg", []), "Hdma": ("deny", "bin", []),
    "Pima.te": ("type", "bin", []), "biopsy": ("class", "bin", ["ID"])}


def load(name):
    from pydataset import data
    t, kind, drop = SPEC[name]
    d = data(name).dropna().drop(columns=drop)
    y = d[t]; X = pd.get_dummies(d.drop(columns=t), drop_first=True).astype(float)
    if kind == "bin":
        y = (y == sorted(y.unique())[-1]).astype(float)
    return X, y.astype(float), kind


def loss(pred, y, kind):
    return np.mean((pred - y[:, None]) ** 2, axis=0) if pred.ndim == 2 else np.mean((pred - y) ** 2)


def f1_models(Xt, yt, Xa, kind, perms):
    n, p = Xt.shape; M = 1 << p
    B = np.zeros((M, p)); b0 = np.zeros(M); card = np.zeros(M, int)
    for mask in range(M):
        ix = [j for j in range(p) if mask >> j & 1]; card[mask] = len(ix)
        if kind == "reg":
            if ix: B[mask, ix] = np.linalg.lstsq(Xt[:, ix], yt, rcond=None)[0]
        else:
            if ix:
                m = LogisticRegression(C=100, max_iter=2000).fit(Xt[:, ix], yt)
                B[mask, ix] = m.coef_[0]; b0[mask] = m.intercept_[0]
            else:
                q = yt.mean(); b0[mask] = np.log(q / (1 - q))
    link = (lambda z: z) if kind == "reg" else (lambda z: 1 / (1 + np.exp(-z)))
    pred = lambda X: link(X @ B.T + b0)
    return pred, card, ["glm"] * M


def f2_models(Xt, yt, kind):
    reg = kind == "reg"; ms = []
    for lr in [.05, .1, .2]:
        for leaves in [8, 16, 31]:
            for l2 in [0, 1]:
                C = HistGradientBoostingRegressor if reg else HistGradientBoostingClassifier
                ms.append(("hgb", C(learning_rate=lr, max_leaf_nodes=leaves, l2_regularization=l2, max_iter=200,
                                    early_stopping=False, random_state=0)))
    for fam, (R, Cl) in {"rf": (RandomForestRegressor, RandomForestClassifier),
                         "et": (ExtraTreesRegressor, ExtraTreesClassifier)}.items():
        for mf in [.33, .67, 1.0]:
            for leaf in [1, 5, 20]:
                for s in [0, 1]:
                    ms.append((fam, (R if reg else Cl)(n_estimators=100, max_features=mf, min_samples_leaf=leaf,
                                                     random_state=s, n_jobs=1)))
    if reg:
        ms += [("lin", Ridge(alpha=a)) for a in [.01, .1, 1, 10, 100, 1000]]
    else:
        ms += [("lin", LogisticRegression(C=c, max_iter=2000)) for c in [.001, .01, .1, 1, 10, 100]]
    fitted = [(f, m.fit(Xt, yt)) for f, m in ms]
    def pred(X):
        return np.column_stack([m.predict(X) if reg else m.predict_proba(X)[:, 1] for _, m in fitted])
    return pred, None, [f for f, _ in fitted]


def importance(pred, Xa, ya, kind, perms):
    base = loss(pred(Xa), ya, kind); p = Xa.shape[1]
    I = np.zeros((len(base), p))
    for j in range(p):
        for perm in perms[j]:
            Xp = Xa.copy(); Xp[:, j] = Xa[perm, j]; I[:, j] += loss(pred(Xp), ya, kind) - base
    return base, I / len(perms[0])


def claims(D):
    return D.min(0) > TAU


def diversity(IS):
    if len(IS) < 2: return None
    rs = [spearmanr(IS[a], IS[b]).statistic for a in range(len(IS)) for b in range(a + 1, len(IS))]
    rs = [r for r in rs if np.isfinite(r)]
    return float(np.mean(rs)) if rs else None


def run_split(X, y, kind, seed, di, fam):
    tr, au = train_test_split(np.arange(len(y)), test_size=.5, random_state=seed,
                              stratify=y if kind == "bin" else None)
    mu, sd = X[tr].mean(0), X[tr].std(0); sd[sd == 0] = 1
    Xt, Xa = (X[tr] - mu) / sd, (X[au] - mu) / sd
    yt, ya = y[tr], y[au]
    if kind == "reg":
        m, s = yt.mean(), yt.std(); yt, ya = (yt - m) / s, (ya - m) / s
    rng = np.random.default_rng(1000 * di + seed)
    perms = [[rng.permutation(len(au)) for _ in range(NPERM)] for _ in range(X.shape[1])]
    if fam == "F1":
        pred, card, labels = f1_models(Xt, yt, Xa, kind, perms)
    else:
        pred, card, labels = f2_models(Xt, yt, kind)
    L, I = importance(pred, Xa, ya, kind, perms)
    if fam == "F1":
        for mask in range(len(L)):
            unused = [j for j in range(X.shape[1]) if not mask >> j & 1]
            assert np.all(I[mask, unused] == 0)
    out = []
    for eps in EPS:
        R = np.where(L <= L.min() * (1 + eps))[0]
        IR = I[R]; D = IR[:, :, None] - IR[:, None, :]; rev = D.min(0) < -TAU
        order = np.argsort(L[R], kind="stable")
        for k in KS:
            rec = dict(eps=eps, k=k, R=int(len(R)), eligible=bool(len(R) >= 2 * k),
                       R_families={f: int(sum(labels[i] == f for i in R)) for f in set(labels)})
            if rec["eligible"]:
                top = order[:k]; assert L[R][top[0]] == L.min()
                c = claims(D[top]); rec["top"] = [int(c.sum()), int((c & rev).sum())]
                rec["top_div"] = diversity(IR[top])
                rec["top_families"] = {f: int(sum(labels[R[i]] == f for i in top)) for f in set(labels)}
                rr = np.random.default_rng(10_000 * di + 100 * seed + k + int(100 * eps) + (0 if fam == "F1" else 5000))
                fr, nc, dv = [], [], []
                for _ in range(DRAWS):
                    sel = rr.choice(len(R), k, replace=False); c = claims(D[sel])
                    nc.append(int(c.sum()))
                    if c.sum(): fr.append((c & rev).sum() / c.sum())
                    dv.append(diversity(IR[sel]))
                dv = [v for v in dv if v is not None]
                rec.update(rand_fcr=float(np.mean(fr)) if fr else None, rand_claims=float(np.mean(nc)),
                           rand_div=float(np.mean(dv)) if dv else None)
            out.append(rec)
    return out


def check():
    I = np.tile(np.array([3., 2., 1.]), (6, 1)); D = I[:, :, None] - I[:, None, :]
    assert claims(D).sum() == 3 and not (claims(D) & (D.min(0) < -TAU)).any()
    print("fixture checks passed", file=sys.stderr)


def run_one(name, fam):
    di = list(SPEC).index(name)
    X, y, kind = load(name)
    h = hashlib.sha256(pd.concat([X, y], axis=1).to_csv(index=False).encode()).hexdigest()
    return dict(kind=kind, n=len(y), p=X.shape[1], columns=list(X.columns), sha256=h,
                splits=[run_split(X.to_numpy(), y.to_numpy(), kind, s, di, fam) for s in SPLITS])


if __name__ == "__main__":
    # usage: python3 prm3_leaderboard_audit.py NAME FAMILY > experiments/results/prm3/NAME_FAMILY.json
    #        python3 prm3_leaderboard_audit.py --merge   (merge per-job files into experiments/results/prm3_raw.json)
    import os, glob
    if sys.argv[1] == "--merge":
        res = {}
        for name in SPEC:
            for fam in ["F1", "F2"]:
                r = json.load(open(f"experiments/results/prm3/{name}_{fam}.json"))
                res.setdefault(name, {k: r[k] for k in ["kind", "n", "p", "columns", "sha256"]})[fam] = r["splits"]
        json.dump(res, open("experiments/results/prm3_raw.json", "w"), indent=1)
    else:
        check()
        json.dump(run_one(sys.argv[1], sys.argv[2]), sys.stdout, indent=1)

"""SM-4 locked test (research/STRUCTURAL_MULTIPLICITY.md, SM-4): test-retest reliability of Rashomon
incomparability and cross-half SM-1 prediction.

  OMP_NUM_THREADS=1 python3 experiments/sm4_reliability.py NAME > experiments/results/sm4/NAME.json
  python3 experiments/sm4_reliability.py --gate
"""
import json, sys, itertools
import numpy as np
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score, cohen_kappa_score

sys.path.insert(0, "experiments")
import sm3b_realdata as b

NAMES = b.NAMES; SEEDS = [0, 1, 2]; CAP = b.CAP; NRAND = b.NRAND


def run_seed(X, y, kind, seed):
    rng = np.random.default_rng(10_000 + seed)
    if len(y) > CAP:
        keep = rng.choice(len(y), CAP, replace=False); X, y = X[keep], y[keep]
    n, p = X.shape; idx = rng.permutation(n); h = n // 2
    halves = {"A": idx[:h], "B": idx[h:2 * h]}
    if kind == "reg":
        mu, sd = y[halves["A"]].mean(), y[halves["A"]].std(); y = (y - mu) / sd
    allf = tuple(range(p))
    subsets = {allf}
    subsets |= {tuple(j for j in allf if j != i) for i in allf}
    subsets |= {tuple(j for j in allf if j not in (a, c)) for a, c in itertools.combinations(allf, 2)}
    while len(subsets) < 1 + p + p * (p - 1) // 2 + NRAND:
        k = int(rng.integers(1, p + 1)); subsets.add(tuple(sorted(rng.choice(p, k, replace=False).tolist())))
    subsets = sorted(subsets, key=lambda s: (-len(s), s))
    out = dict(n=int(n), p=int(p))
    for name, rows in halves.items():
        tr, au = rows[: len(rows) // 2], rows[len(rows) // 2:]
        perms = [[rng.permutation(len(au)) for _ in range(3)] for _ in range(p)]
        st = b.stage(X, y, kind, tr, au, subsets, perms, p)
        st["rho"] = np.nan_to_num(np.abs(spearmanr(X[tr]).statistic)).tolist()
        out[name] = st
    return out


def gate():
    res = {}
    for name in NAMES:
        d = json.load(open(f"experiments/results/sm4/{name}.json"))
        la, lb, s_sm, s_rho, s_min = [], [], [], [], []
        for sd in d["seeds"]:
            A, B = sd["A"], sd["B"]
            for i, j in itertools.combinations(range(sd["p"]), 2):
                la.append(int(A["incomparable"][i][j])); lb.append(int(B["incomparable"][i][j]))
                s_sm.append(-max(A["U1"][i], A["U1"][j])); s_rho.append(A["rho"][i][j]); s_min.append(A["minority"][i][j])
        row = dict(pairs=len(lb), incomparable_rate_A=float(np.mean(la)), incomparable_rate_B=float(np.mean(lb)),
                   kappa=float(cohen_kappa_score(la, lb)) if len(set(la)) > 1 or len(set(lb)) > 1 else None)
        if len(lb) >= 5 and 0 < sum(lb) < len(lb):
            row.update(eligible=True, auc_sm1=roc_auc_score(lb, s_sm), auc_corr=roc_auc_score(lb, s_rho),
                       auc_retest=roc_auc_score(lb, s_min))
            row["diff_vs_best_baseline"] = row["auc_sm1"] - max(row["auc_corr"], row["auc_retest"])
        else:
            row["eligible"] = False
        res[name] = row
    ks = [r["kappa"] for r in res.values() if r["kappa"] is not None]
    el = [r for r in res.values() if r["eligible"]]
    wins = sum(r["diff_vs_best_baseline"] >= .05 for r in el)
    med = lambda k: float(np.median([r[k] for r in el])) if el else None
    mk = float(np.median(ks)) if ks else None
    res["summary"] = dict(median_kappa=mk, q1=("low" if mk < .4 else "high" if mk > .6 else "ambiguous"),
                          eligible=len(el), wins=wins, q2_passed=bool(len(el) >= 6 and wins >= .7 * len(el)),
                          median_auc_sm1=med("auc_sm1"), median_auc_corr=med("auc_corr"), median_auc_retest=med("auc_retest"))
    json.dump(res, open("experiments/results/sm4_gate.json", "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    if sys.argv[1] == "--gate":
        gate()
    else:
        X, y, kind, cols = b.load(sys.argv[1])
        seeds = []
        for s in SEEDS:
            seeds.append(run_seed(X, y, kind, s)); print(sys.argv[1], "seed", s, file=sys.stderr, flush=True)
        json.dump(dict(name=sys.argv[1], kind=kind, columns=cols, seeds=seeds), sys.stdout)

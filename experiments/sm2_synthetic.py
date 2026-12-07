"""SM-2 locked synthetic sanity check (protocol: research/STRUCTURAL_MULTIPLICITY.md, SM-2).

Run one case per job, then summarise:
  OMP_NUM_THREADS=1 python3 experiments/sm2_synthetic.py A > experiments/results/sm2/A.json   (A, B, C1, C2)
  python3 experiments/sm2_synthetic.py --summary
"""
import json, sys, itertools
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

EPS = 0.05; NS = [250, 1000, 4000, 16000]; REPS = 10; P = 4
CONFIGS = [dict(learning_rate=.1, max_leaf_nodes=15), dict(learning_rate=.05, max_leaf_nodes=31)]
TRUE_U = {"A": (0.0004, 0.0, 0.356), "B": (0.4275, 0.19, None), "C1": (0.0099, 0.0, 1.0), "C2": (0.2, 0.0, 1.0)}


def draw(case, n, rng):
    X = rng.normal(size=(n, P))
    if case == "A":
        X[:, 0] = rng.uniform(-1, 1, n); X[:, 1] = X[:, 0] ** 2 + rng.normal(0, .01, n); m = 2 * X[:, 0] ** 2 + X[:, 2]
    elif case == "B":
        X[:, 1] = .9 * X[:, 0] + np.sqrt(1 - .81) * rng.normal(size=n); m = 1.5 * X[:, 0] - X[:, 1] + X[:, 2]
    else:
        tau = .1 if case == "C1" else .5
        X[:, 1] = X[:, 0] + rng.normal(0, tau, n); m = X[:, 0] + X[:, 2]
    return X, m + rng.normal(0, .5, n)


def run(case):
    out = []
    subsets = [s for k in range(P + 1) for s in itertools.combinations(range(P), k)]
    for n in NS:
        for rep in range(REPS):
            rng = np.random.default_rng(1000 * NS.index(n) + rep + 100000 * list(TRUE_U).index(case))
            Xt, yt = draw(case, n, rng); Xa, ya = draw(case, n, rng)
            perms = [[rng.permutation(n) for _ in range(3)] for _ in range(P)]
            L, I, used = [], [], []
            for s in subsets:
                for cfg in CONFIGS:
                    if s:
                        f = HistGradientBoostingRegressor(max_iter=150, early_stopping=False, random_state=0, **cfg)
                        f.fit(Xt[:, s], yt); pred = lambda X: f.predict(X[:, s])
                    else:
                        c = yt.mean(); pred = lambda X: np.full(len(X), c)
                    base = np.mean((pred(Xa) - ya) ** 2); imp = np.zeros(P)
                    for j in s:
                        for pm in perms[j]:
                            Xp = Xa.copy(); Xp[:, j] = Xa[pm, j]; imp[j] += np.mean((pred(Xp) - ya) ** 2) - base
                        imp[j] /= 3
                    L.append(base); I.append(imp); used.append(set(s))
            L = np.array(L); I = np.array(I); R = L <= L.min() + EPS
            d = I[R, 0] - I[R, 1]
            one_over_two, two_over_one = bool(d.min() > 0), bool(d.max() < 0)
            Uhat = lambda S: float(min(l for l, u in zip(L, used) if not (u & S)) - L.min())
            out.append(dict(n=n, rep=rep, R=int(R.sum()), consensus_1_over_2=one_over_two, consensus_2_over_1=two_over_one,
                            incomparable=not (one_over_two or two_over_one),
                            U1_hat=Uhat({0}), U2_hat=Uhat({1}), U12_hat=Uhat({0, 1}),
                            corr12=float(np.corrcoef(Xt[:, 0], Xt[:, 1])[0, 1])))
            print(case, n, rep, out[-1]["R"], out[-1]["incomparable"], file=sys.stderr, flush=True)
    return out


def summary():
    res = {}
    for case in TRUE_U:
        rows = json.load(open(f"experiments/results/sm2/{case}.json"))
        res[case] = {"true_U": TRUE_U[case], "by_n": {}}
        for n in NS:
            r = [x for x in rows if x["n"] == n]
            res[case]["by_n"][n] = dict(incomparable_rate=np.mean([x["incomparable"] for x in r]),
                                        mean_R=np.mean([x["R"] for x in r]),
                                        U1_hat=np.mean([x["U1_hat"] for x in r]), U2_hat=np.mean([x["U2_hat"] for x in r]),
                                        U12_hat=np.mean([x["U12_hat"] for x in r]), corr12=np.mean([x["corr12"] for x in r]))
    big = {c: res[c]["by_n"][16000]["incomparable_rate"] for c in res}
    res["gate"] = dict(rates_n16000=big, passed=bool(big["A"] >= .8 and big["C1"] >= .8 and big["B"] <= .2 and big["C2"] <= .2))
    json.dump(res, open("experiments/results/sm2_summary.json", "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    if sys.argv[1] == "--summary":
        summary()
    else:
        json.dump(run(sys.argv[1]), sys.stdout, indent=1)

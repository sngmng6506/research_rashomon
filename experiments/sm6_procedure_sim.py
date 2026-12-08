"""SM-6 locked simulation of the three-way consensus procedure (research/STRUCTURAL_MULTIPLICITY.md, SM-6).
Run: OPENBLAS_NUM_THREADS=1 python3 experiments/sm6_procedure_sim.py
Writes experiments/results/sm6_sim.json.
"""
import json, sys
import numpy as np
from sklearn.preprocessing import PolynomialFeatures

EPS = 0.04; NS = [250, 1000, 4000, 16000]; REPS = 200; Z = 2.241; P = 5
TRUTH = {"D1": dict(I1=4.0, I2=1.0, D=3.0, a2=5.0, status="1>2"),
         "D2": dict(I1=.01 / 1.01, I2=0.0, D=.01 / 1.01, a2=.01 / 1.01, status="incomparable"),
         "D3": dict(I1=2.25 * .19, I2=.19, D=2.25 * .19 - .19, a2=.36 + .1225 - 2 * .6 * .35 * .9, status="1>2"),
         "D4": dict(I1=0.0, I2=0.0, D=0.0, a2=0.0, status="incomparable")}


def draw(design, n, rng):
    X = rng.normal(size=(n, P)); e = rng.normal(size=n)
    if design == "D1":
        y = 2 * X[:, 0] + X[:, 1] + e
    elif design == "D2":
        X[:, 1] = X[:, 0] + .1 * rng.normal(size=n); y = X[:, 0] + X[:, 2] + e
    elif design == "D3":
        X[:, 1] = .9 * X[:, 0] + np.sqrt(.19) * rng.normal(size=n); y = 1.5 * X[:, 0] - X[:, 1] + X[:, 2] + e
    else:
        X[:, 1] = np.abs(X[:, 0]); y = X[:, 0] ** 2 + X[:, 2] + e
    return X, y


def true_funcs(design, X):
    """Analytic m, m_{-1}, m_{-2} (used only for the Monte Carlo check of TRUTH)."""
    x1, x2, x3 = X[:, 0], X[:, 1], X[:, 2]
    if design == "D1": return 2 * x1 + x2, x2, 2 * x1
    if design == "D2": return x1 + x3, x2 / 1.01 + x3, x1 + x3
    if design == "D3": return 1.5 * x1 - x2 + x3, .35 * x2 + x3, .6 * x1 + x3
    return x1 ** 2 + x3, x2 ** 2 + x3, x1 ** 2 + x3


def mc_check():
    rng = np.random.default_rng(123)
    for d, t in TRUTH.items():
        X, y = draw(d, 1_000_000, rng); m, m1, m2 = true_funcs(d, X)
        I1, I2, a2 = np.mean((m - m1) ** 2), np.mean((m - m2) ** 2), np.mean((m2 - m1) ** 2)
        for k, v in [("I1", I1), ("I2", I2), ("a2", a2), ("D", I1 - I2)]:
            assert abs(v - t[k]) < 0.01 * max(1, abs(t[k])), (d, k, v, t[k])
    print("Monte Carlo check of analytic truths passed", file=sys.stderr)


POLY = PolynomialFeatures(2, include_bias=True)


def fit(Xtr, ttr):
    F = POLY.fit_transform(Xtr); coef = np.linalg.lstsq(F, ttr, rcond=None)[0]
    return lambda Xn: POLY.fit_transform(Xn) @ coef


def estimate(X, y, rng):
    n = len(y); fold = rng.permutation(n) % 2
    cols1 = [c for c in range(P) if c != 0]; cols2 = [c for c in range(P) if c != 1]
    phi1, phi2, psi, chi = (np.zeros(n) for _ in range(4))
    for k in (0, 1):
        tr, ev = fold != k, fold == k
        m = fit(X[tr], y[tr]); m1 = fit(X[tr][:, cols1], y[tr]); m2 = fit(X[tr][:, cols2], y[tr])
        r2 = fit(X[tr][:, cols2], m1(X[tr][:, cols1]))   # E[m_{-1} | X_{-2}]
        r1 = fit(X[tr][:, cols1], m2(X[tr][:, cols2]))   # E[m_{-2} | X_{-1}]
        Xe, ye = X[ev], y[ev]
        M, M1, M2 = m(Xe), m1(Xe[:, cols1]), m2(Xe[:, cols2]); R1, R2 = r1(Xe[:, cols1]), r2(Xe[:, cols2])
        phi1[ev] = (ye - M1) ** 2 - (ye - M) ** 2
        phi2[ev] = (ye - M2) ** 2 - (ye - M) ** 2
        psi[ev] = (ye - M1) ** 2 - (ye - M2) ** 2
        chi[ev] = (M2 - M1) ** 2 + 2 * (M2 - R2) * (ye - M2) + 2 * (M1 - R1) * (ye - M1)
    est = lambda v: (v.mean(), v.std(ddof=1) / np.sqrt(n))
    return {k: est(v) for k, v in dict(I1=phi1, I2=phi2, D=psi, a2=chi).items()}


def decide(E, eps=EPS):
    ucb = {k: v[0] + Z * v[1] for k, v in E.items()}; lcb = {k: v[0] - Z * v[1] for k, v in E.items()}
    a_u, a_l = np.sqrt(max(ucb["a2"], 0)), np.sqrt(max(lcb["a2"], 0)); s = np.sqrt(eps)
    hold12 = lcb["D"] > eps + 2 * s * a_u
    hold21 = -ucb["D"] > eps + 2 * s * a_u
    fail12 = ucb["D"] <= 0 or ucb["I1"] <= eps or ucb["D"] <= 2 * s * a_l - eps
    fail21 = lcb["D"] >= 0 or ucb["I2"] <= eps or -lcb["D"] <= 2 * s * a_l - eps
    if hold12: return "1>2"
    if hold21: return "2>1"
    if fail12 and fail21: return "incomparable"
    return "undetermined"


if __name__ == "__main__":
    mc_check()
    res = {}
    for di, d in enumerate(TRUTH):
        res[d] = {}
        for ni, n in enumerate(NS):
            rng = np.random.default_rng(10_000 * di + 100 * ni)
            dec = []; cover = {k: 0 for k in ["I1", "I2", "D", "a2"]}
            for r in range(REPS):
                X, y = draw(d, n, rng); E = estimate(X, y, rng); dec.append(decide(E))
                for k in cover:
                    cover[k] += int(E[k][0] - Z * E[k][1] <= TRUTH[d][k] <= E[k][0] + Z * E[k][1])
            c = {s: dec.count(s) / REPS for s in ["1>2", "2>1", "incomparable", "undetermined"]}
            truth = TRUTH[d]["status"]
            c["correct"] = c[truth]
            c["false_consensus"] = (c["1>2"] + c["2>1"]) if truth == "incomparable" else c["2>1" if truth == "1>2" else "1>2"]
            c["false_incomparable"] = c["incomparable"] if truth != "incomparable" else 0.0
            c["two_sided_coverage"] = {k: v / REPS for k, v in cover.items()}
            res[d][n] = c
            print(d, n, {k: round(v, 3) for k, v in c.items() if k != "two_sided_coverage"}, file=sys.stderr, flush=True)
    g1 = all(res[d][n]["false_consensus"] <= .08 and res[d][n]["false_incomparable"] <= .08 for d in res for n in NS)
    big = {d: res[d][16000]["correct"] for d in res}
    mono = all(res[d][NS[k + 1]]["undetermined"] <= res[d][NS[k]]["undetermined"] + .05 for d in res for k in range(len(NS) - 1))
    res["gate"] = dict(G1_validity=g1, correct_at_16000=big, G2_power=bool(all(v >= .8 for v in big.values()) and mono),
                       undetermined_monotone=mono)
    json.dump(res, open("experiments/results/sm6_sim.json", "w"), indent=1)
    print(json.dumps(res["gate"], indent=1))

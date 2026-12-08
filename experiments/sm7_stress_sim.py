"""SM-7 locked stress simulation (research/STRUCTURAL_MULTIPLICITY.md, SM-7).
Jobs:   python experiments/sm7_stress_sim.py job ARM DESIGN   (ARM in POLY, HGB)
Merge:  python experiments/sm7_stress_sim.py merge
Writes experiments/results/sm7/<ARM>_<DESIGN>.json and experiments/results/sm7_sim.json.
Run with OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1.
"""
import glob, json, os, sys
from itertools import combinations
import numpy as np
from scipy.stats import norm
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.preprocessing import PolynomialFeatures

EPS = 0.04; NS = [250, 1000, 4000, 16000]; REPS = 200; ALPHA = .05
OUT = "experiments/results/sm7"
B_DESIGNS = {"B1": [1.2959, 1.0, 0, 0, 0], "B2": [1.2696, 1.0, 0, 0, 0],
             "B4": [1.2807, 1.0, 0, 0, 0], "B3": [1.0, .98, 0, 0, 0],
             "M1": [1.6, 1.4, 1.0, 1.0, .5, 0.0]}
SM6_TRUTH = {"D1": "1>2", "D2": "incomparable", "D3": "1>2", "D4": "incomparable"}
ARMS = {"POLY": ["B1", "B2", "B4", "B3", "M1"], "HGB": ["D1", "D2", "D3", "D4", "B1", "B2", "B4", "B3"]}


def vstar(bi, bj, eps=EPS):
    s1 = np.linspace(0, np.sqrt(eps), 200_001); s2 = np.sqrt(np.maximum(eps - s1 ** 2, 0))
    return float(((bi - s1) ** 2 - (bj + s2) ** 2).min())


def pair_truth(b, i, j):
    if vstar(b[i], b[j]) > 0: return "1>2"
    if vstar(b[j], b[i]) > 0: return "2>1"
    return "incomparable"


def draw(design, n, rng):
    if design in B_DESIGNS:
        b = np.array(B_DESIGNS[design]); X = rng.normal(size=(n, len(b)))
        return X, X @ b + rng.normal(size=n)
    X = rng.normal(size=(n, 5)); e = rng.normal(size=n)
    if design == "D1":
        y = 2 * X[:, 0] + X[:, 1] + e
    elif design == "D2":
        X[:, 1] = X[:, 0] + .1 * rng.normal(size=n); y = X[:, 0] + X[:, 2] + e
    elif design == "D3":
        X[:, 1] = .9 * X[:, 0] + np.sqrt(.19) * rng.normal(size=n); y = 1.5 * X[:, 0] - X[:, 1] + X[:, 2] + e
    else:
        X[:, 1] = np.abs(X[:, 0]); y = X[:, 0] ** 2 + X[:, 2] + e
    return X, y


POLY = PolynomialFeatures(2, include_bias=True)


def make_fit(arm):
    if arm == "POLY":
        def fit(Xtr, ttr):
            coef = np.linalg.lstsq(POLY.fit_transform(Xtr), ttr, rcond=None)[0]
            return lambda Xn: POLY.fit_transform(Xn) @ coef
    else:
        def fit(Xtr, ttr):
            m = HistGradientBoostingRegressor(max_iter=300, early_stopping=True, random_state=0).fit(Xtr, ttr)
            return m.predict
    return fit


def estimate(X, y, pairs, fit, rng):
    """Cross-fitted influence values for I_k, D_ij, a2_ij; returns {name: (est, se)}."""
    n, p = X.shape; fold = rng.permutation(n) % 2
    feats = sorted({k for pr in pairs for k in pr})
    drop = {k: [c for c in range(p) if c != k] for k in feats}
    phi = {k: np.zeros(n) for k in feats}
    psi = {pr: np.zeros(n) for pr in pairs}; chi = {pr: np.zeros(n) for pr in pairs}
    for f in (0, 1):
        tr, ev = fold != f, fold == f
        Xt, yt, Xe, ye = X[tr], y[tr], X[ev], y[ev]
        m = fit(Xt, yt); M = m(Xe)
        mk = {k: fit(Xt[:, drop[k]], yt) for k in feats}
        Mk = {k: mk[k](Xe[:, drop[k]]) for k in feats}
        for k in feats:
            phi[k][ev] = (ye - Mk[k]) ** 2 - (ye - M) ** 2
        for (i, j) in pairs:
            rj = fit(Xt[:, drop[j]], mk[i](Xt[:, drop[i]]))   # E[m_{-i} | X_{-j}]
            ri = fit(Xt[:, drop[i]], mk[j](Xt[:, drop[j]]))   # E[m_{-j} | X_{-i}]
            Rj, Ri = rj(Xe[:, drop[j]]), ri(Xe[:, drop[i]])
            psi[(i, j)][ev] = (ye - Mk[i]) ** 2 - (ye - Mk[j]) ** 2
            chi[(i, j)][ev] = (Mk[j] - Mk[i]) ** 2 + 2 * (Mk[j] - Rj) * (ye - Mk[j]) + 2 * (Mk[i] - Ri) * (ye - Mk[i])
    est = lambda v: (float(v.mean()), float(v.std(ddof=1) / np.sqrt(n)))
    E = {f"I{k}": est(v) for k, v in phi.items()}
    for pr in pairs:
        E[f"D{pr}"] = est(psi[pr]); E[f"a2{pr}"] = est(chi[pr])
    return E


def decide(E, i, j, z, eps=EPS):
    D, a2, Ii, Ij = E[f"D{(i, j)}"], E[f"a2{(i, j)}"], E[f"I{i}"], E[f"I{j}"]
    lD, uD = D[0] - z * D[1], D[0] + z * D[1]
    a_u = np.sqrt(max(a2[0] + z * a2[1], 0)); a_l = np.sqrt(max(a2[0] - z * a2[1], 0)); s = np.sqrt(eps)
    if lD > eps + 2 * s * a_u: return "1>2"
    if -uD > eps + 2 * s * a_u: return "2>1"
    fail12 = uD <= 0 or Ii[0] + z * Ii[1] <= eps or uD <= 2 * s * a_l - eps
    fail21 = lD >= 0 or Ij[0] + z * Ij[1] <= eps or -lD <= 2 * s * a_l - eps
    return "incomparable" if (fail12 and fail21) else "undetermined"


def classify(dec, truth):
    fc = dec in ("1>2", "2>1") and dec != truth
    fi = dec == "incomparable" and truth != "incomparable"
    return fc, fi


def job(arm, design):
    fit = make_fit(arm)
    if design == "M1":
        b = B_DESIGNS["M1"]; pairs = list(combinations(range(6), 2))
        truths = {pr: pair_truth(b, *pr) for pr in pairs}
        z = norm.ppf(1 - ALPHA / (2 * (6 + 2 * len(pairs))))
    else:
        pairs = [(0, 1)]
        truths = {(0, 1): pair_truth(B_DESIGNS[design], 0, 1) if design in B_DESIGNS else SM6_TRUTH[design]}
        z = norm.ppf(1 - ALPHA / 8)
    res = {"truths": {str(k): v for k, v in truths.items()}, "z": z}
    for ni, n in enumerate(NS):
        rng = np.random.default_rng(1_000 * (list(ARMS[arm]).index(design) + 1) + 10 * ni + (0 if arm == "POLY" else 7))
        counts = {s: 0 for s in ["1>2", "2>1", "incomparable", "undetermined"]}
        fwer = 0; correct_share = []; fc_n = fi_n = 0
        for r in range(REPS):
            X, y = draw(design, n, rng); E = estimate(X, y, pairs, fit, rng)
            any_err = False; corr = 0
            for pr in pairs:
                d = decide(E, *pr, z); t = truths[pr]
                fc, fi = classify(d, t); any_err |= fc or fi; corr += d == t
                if len(pairs) == 1:
                    counts[d] += 1; fc_n += fc; fi_n += fi
            fwer += any_err; correct_share.append(corr / len(pairs))
        cell = dict(fwer=fwer / REPS, correct_share=float(np.mean(correct_share)))
        if len(pairs) == 1:
            cell.update({k: v / REPS for k, v in counts.items()})
            cell.update(false_consensus=fc_n / REPS, false_incomparable=fi_n / REPS)
        res[n] = cell
        print(arm, design, n, cell, file=sys.stderr, flush=True)
    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(f"{OUT}/{arm}_{design}.json", "w"), indent=1)


def merge():
    res = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(f"{OUT}/*.json"))}
    g1_fail = []
    for name, r in res.items():
        for n in map(str, NS):
            c = r[n]
            if name.endswith("M1"):
                if c["fwer"] > .08: g1_fail.append((name, n, "fwer", c["fwer"]))
            else:
                if c["false_consensus"] > .08: g1_fail.append((name, n, "fc", c["false_consensus"]))
                if c["false_incomparable"] > .08: g1_fail.append((name, n, "fi", c["false_incomparable"]))
    g2 = {d: res[f"HGB_{d}"]["16000"]["correct_share"] for d in ["D1", "D2", "D3", "D4"] if f"HGB_{d}" in res}
    gate = dict(G1_validity=not g1_fail, G1_failures=g1_fail,
                G1_poly_only=not [f for f in g1_fail if f[0].startswith("POLY")],
                G2_hgb_correct_at_16000=g2, G2_power=bool(g2) and all(v >= .8 for v in g2.values()))
    res["gate"] = gate
    json.dump(res, open("experiments/results/sm7_sim.json", "w"), indent=1)
    print(json.dumps(gate, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "job":
        job(sys.argv[2], sys.argv[3])
    else:
        merge()

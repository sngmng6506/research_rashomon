"""SM-5 exact numerical check of the population pairwise-consensus characterisation (research/STRUCTURAL_MULTIPLICITY.md, SM-5).

Discrete X with finite support, so L2(P_X) is finite-dimensional and every object is exact:
  m = E[Y|X], Rashomon set B = {f : ||f - m||_P^2 <= eps}, I_k(f) = ||P_k f||_P^2 with P_k = I - E[. | X_{-k}].
Checks, over random instances:
  (a) U_k = min over f not depending on X_k of ||f - m||^2 equals I_k(m);
  (b) exact TRS value v* = min_{f in B} I_i(f) - I_j(f) lies between the lower bound D - 2 sqrt(eps)||Am|| - eps
      and the upper bounds D - 2 sqrt(eps)||Am|| + eps<Au,u> (u = Am/||Am||) and D - eps (when A has eigenvalue -1);
  (c) an exact duplicate X_j = g(X_{-j}) gets I_j(f) = 0 for every f (ties, never reversals).
Run: python3 experiments/sm5_trs_check.py
"""
import itertools, numpy as np


def instance(rng, levels=(2, 3, 3), dup=False):
    pts = np.array(list(itertools.product(*[range(l) for l in levels])), float)
    w = rng.dirichlet(np.ones(len(pts)) * .7)
    if dup:  # make X_3 a deterministic function of X_1, X_2 by zeroing other cells
        keep = pts[:, 2] == (pts[:, 0] + pts[:, 1]) % levels[2]
        w = np.where(keep, w, 0); w /= w.sum()
    m = rng.normal(size=len(pts))
    return pts, w, m


def cond_proj(pts, w, k):
    """Matrix E_{-k}: (E f)(x) = sum over x' with x'_{-k} = x_{-k} of w(x') f(x') / sum w."""
    K = len(pts); E = np.zeros((K, K)); others = np.delete(pts, k, axis=1)
    for a in range(K):
        same = np.all(others == others[a], axis=1) & (w > 0)
        if w[a] > 0 and same.any():
            E[a, same] = w[same] / w[same].sum()
    return E


def trs_min(B, b, c, r2):
    """min g'Bg + 2b'g + c s.t. g'g <= r2 (B symmetric), via eigendecomposition and bisection (hard case handled)."""
    lam, Q = np.linalg.eigh(B); bt = Q.T @ b; lmin = lam[0]
    def g_of(mu): return -bt / (lam + mu)
    def val(gt): return gt @ (lam * gt) + 2 * bt @ gt + c
    best = np.inf
    if lmin > 0:
        gt = g_of(0.0)
        if gt @ gt <= r2: best = val(gt)
    lo = max(0.0, -lmin) + 1e-12; hi = lo + 1.0
    while (g_of(hi) @ g_of(hi)) > r2: hi *= 2
    if (g_of(lo) @ g_of(lo)) >= r2:
        for _ in range(200):
            mid = (lo + hi) / 2
            (lo, hi) = (mid, hi) if g_of(mid) @ g_of(mid) > r2 else (lo, mid)
        best = min(best, val(g_of(hi)))
    else:  # hard case: add component along the bottom eigenvector
        gt = np.where(np.isclose(lam, lmin), 0.0, -bt / np.where(np.isclose(lam, lmin), 1, lam - lmin))
        extra = max(r2 - gt @ gt, 0.0); e = np.isclose(lam, lmin).astype(float); e /= np.linalg.norm(e)
        best = min(best, val(gt + np.sqrt(extra) * e))
    return best


def check(rng, dup=False):
    pts, w, m = instance(rng, dup=dup)
    S = np.where(w > 0)[0]; pts, w, m = pts[S], w[S], m[S]
    Wh = np.diag(np.sqrt(w)); Wih = np.diag(1 / np.sqrt(w))
    P = [np.eye(len(w)) - cond_proj(pts, w, k) for k in range(pts.shape[1])]
    ip = lambda f, g: float(np.sum(w * f * g))
    I = lambda k, f: ip(P[k] @ f, P[k] @ f)
    # (a) U_k = I_k(m): best f measurable in X_{-k} is E_{-k} m
    for k in range(3):
        Uk = ip(m - (np.eye(len(w)) - P[k]) @ m, m - (np.eye(len(w)) - P[k]) @ m)
        assert abs(Uk - I(k, m)) < 1e-10
    out = []
    for i, j in [(0, 1), (0, 2), (1, 2)]:
        A = P[i].T @ np.diag(w) @ P[i] - P[j].T @ np.diag(w) @ P[j]       # q(f) = f' A f in the P-weighted metric
        As = Wih @ A @ Wih; ms = Wh @ m                                   # Euclidean coordinates: f = Wih h
        eps = float(rng.uniform(.01, .5)) * ip(m, m)
        D = I(i, m) - I(j, m)
        vstar = trs_min(As, As @ ms, ms @ As @ ms, eps)
        Am = Wih @ As @ ms; nAm = np.sqrt(max(ip(Am, Am), 0))             # (P_i - P_j)-type operator applied to m, P-norm
        lam = np.linalg.eigvalsh(As)
        lower = D - 2 * np.sqrt(eps) * nAm - eps
        u = As @ ms / max(np.linalg.norm(As @ ms), 1e-300)
        upper1 = D - 2 * np.sqrt(eps) * nAm + eps * float(u @ As @ u)
        assert lam.min() >= -1 - 1e-9 and lam.max() <= 1 + 1e-9
        assert lower <= vstar + 1e-9, (lower, vstar)
        assert vstar <= upper1 + 1e-9, (vstar, upper1)
        if lam.min() < -1 + 1e-9:
            assert vstar <= D - eps + 1e-9
        out.append((D, eps, vstar, lower, upper1, lam.min()))
    if dup:
        f = rng.normal(size=len(w)); assert I(2, f) < 1e-12 and I(2, m) < 1e-12
    return out


if __name__ == "__main__":
    rng = np.random.default_rng(0); rows = []
    for t in range(300):
        rows += check(rng, dup=(t % 3 == 0))
    rows = np.array(rows)
    gap = rows[:, 4] - rows[:, 3]
    print(f"{len(rows)} pair instances: all bounds hold; lambda_min(A) in [-1,1]; U_k = I_k(m); duplicates get I = 0.")
    print(f"consensus (v*>0): {np.mean(rows[:,2]>0):.3f} | decided by sufficient bound (lower>0): {np.mean(rows[:,3]>0):.3f} "
          f"| decided not-consensus by upper bound (upper<=0): {np.mean(rows[:,4]<=0):.3f} | undecided by bounds: {np.mean((rows[:,3]<=0)&(rows[:,4]>0)):.3f}")
    print(f"sandwich width / eps: median {np.median(gap/rows[:,1]):.2f}, max {np.max(gap/rows[:,1]):.2f}")

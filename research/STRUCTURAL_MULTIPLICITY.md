# SM — structural vs statistical explanation multiplicity (2026-12-07)

Question: when near-optimal models disagree on a feature-importance order, does the disagreement vanish with more data (statistical) or persist in the population Rashomon set (structural)? Can target-relative redundancy, not feature correlation, tell the two apart? Literature map: Claude Doc "Rashomon x IB x Tabular XAI 선행연구 지도" (2026-12-07).

## SM-0 prior-art check (primary sources, 2026-12-07)
- Fisher, Rudin, Dominici, JMLR 2019 (MCR): finite-sample outer/inner bounds for population MCR exist (Theorems 4-6, Proposition 7), but the authors call the intervals impractically large and use bootstrap for point estimates. Single covariate block only; no pairwise order. Conditional MR (Section 8.2) isolates information in X1 not available from X2.
- Caraker, Arnold, Rhoads, arXiv:2605.21492 (2026 preprint; HTML read in 100k-character slices end to end): impossibility under collinearity; groups found by an absolute correlation threshold |rho| > 0.5 (Section 9.4 workflow, |rho| > 0.3 for German Credit); instability requires both high correlation and similar importance (Section 10.11); claims the ranking problem persists "even with infinite data" for symmetric collinear groups (Section 13). Diagnostics scale with the number of trained models M, not with n; no n-scaling experiment. The open-problems paragraph states that mutual information is the exact boundary between possible and impossible ranking (Lean file MutualInformation.lean, contents not inspected): Q2 below is therefore at risk of overlap.
- Parikh, arXiv:2601.06730 (working manuscript): statistical / structural / procedural taxonomy, no diagnostic, no experiments; collinearity placed under statistical or procedural sources.
- Westphal et al., AISTATS 2025 (PIDF): per-feature redundancy and synergy w.r.t. Y; no link to Rashomon sets.
Decision: the pairwise, n-scaling diagnosis of statistical vs structural incomparability is not covered by these sources. Novelty remains unverified beyond these four.

## SM-1 — DERIVED (elementary; novelty not claimed)
Setting: features X = (X_1..X_p), target Y, loss l, model class F, risk R(f) = E l(f(X), Y), R* = min_F R. For S subset of [p], F_{-S} = {f in F : f does not depend on X_S}; assume F_{-S} subset F and minima attained. Dispensability cost U_S = min_{F_{-S}} R - R* >= 0. Rashomon set R_eps = {f in F : R(f) <= R* + eps}. Importance I : F -> R^p is faithful if I_k(f) = 0 when f does not depend on X_k and I_k(f) > 0 when it does (non-trivially on the support). Model reliance, SHAP-type and drop-column measures satisfy the first part; the second holds for the usual measures except in degenerate cases.

Proposition 1. If U_i <= eps, then F_{-i} contains a model f in R_eps with I_i(f) = 0. Hence the claim "i is more important than j" fails in R_eps for every j with I_j(f) > 0 for that f.
Proof: take f in argmin_{F_{-i}} R; R(f) = R* + U_i <= R* + eps.

Corollary 2 (redundancy-driven incomparability). If U_i <= eps, U_j <= eps and U_{ij} > eps, then every model in F_{-i} cap R_eps depends on X_j and every model in F_{-j} cap R_eps depends on X_i. Under a faithful importance neither strict order between i and j is a consensus claim: the pair is incomparable in the population eps-Rashomon set, for any sample size.

Proposition 3 (necessity). If U_i > eps, every model in R_eps depends on X_i (I_i > 0). This does not fix the order between two necessary features; ambiguity among necessary features with close importance ("magnitude-type") depends on the importance definition and is outside SM-1.

Information-theoretic reading. With F all measurable functions: under log loss U_S = I(Y; X_S | X_{-S}) (conditional mutual information); under squared loss U_S = E[(m(X) - E[m(X) | X_{-S}])^2] with m = E[Y | X] (LOCO / Williamson-type importance). The Corollary 2 condition "each dispensable, jointly necessary" is target-relative redundancy conditional on the remaining features. It needs no correlation: if Y depends on X_1 only through h(X_1) and X_2 = h(X_1), then U_1 = U_2 = 0 whatever corr(X_1, X_2) is (zero for h(x) = x^2 with symmetric X_1).

Finite samples. An empirical Rashomon set built from held-out risk contains models whose population excess risk is up to eps plus an estimation error delta_n. Pairs that satisfy the Corollary 2 condition only at level eps + delta_n look incomparable at small n and become comparable as delta_n -> 0 (statistical). Diagnostic to test: estimate U_i, U_j, U_ij with uncertainty; predict "structural" when U_i, U_j < eps < U_ij, "not redundancy-structural" otherwise.

## Candidate claims to test (not yet tested)
- SM-H1: the Corollary 2 prediction separates pairs whose observed incomparability persists as n grows from pairs whose incomparability disappears, better than the correlation-threshold grouping (|rho| > 0.5) used by Caraker et al.
- SM-H2 (at risk of overlap with Caraker's MI result): target-relative redundancy predicts incomparable pairs better than feature-feature dependence on real tabular data.

## SM-2 — locked synthetic sanity protocol (written before running)
Purpose: check that SM-1 predicts which observed incomparabilities persist as n grows, in four constructed cases where the correlation-threshold rule (|rho| > 0.5) and SM-1 disagree. This is a measurement check, not evidence for SM-H1 on real data.

Features X1..X4, X3 ~ N(0,1) useful, X4 ~ N(0,1) noise, Y noise N(0, 0.5^2), eps = 0.05 (absolute held-out MSE). Pair of interest (X1, X2).
- A nonlinear redundancy: X1 ~ U(-1,1), X2 = X1^2 + N(0, 0.01^2), Y = 2 X1^2 + X3 + noise. corr(X1,X2) ~ 0. U_1 ~ 0.0004, U_2 = 0, U_12 = 4 Var(X1^2) = 0.356. SM-1: structural. Correlation rule: not grouped.
- B correlated, both necessary: (X1,X2) Gaussian, rho 0.9, Y = 1.5 X1 - X2 + X3 + noise. U_1 = 2.25 (1-0.81) = 0.4275, U_2 = 0.19. SM-1: not redundancy-structural (expect incomparability to vanish with n). Correlation rule: grouped.
- C1 near-duplicate: X1 ~ N(0,1), X2 = X1 + N(0, 0.1^2), Y = X1 + X3 + noise. U_2 = 0, U_1 = 0.01/1.01 = 0.0099, U_12 = 1. SM-1: structural. Correlation rule: grouped.
- C2 noisy proxy: as C1 with X2 = X1 + N(0, 0.5^2). U_1 = 0.25/1.25 = 0.2. SM-1: not structural. Correlation rule: grouped (rho 0.89).
Model class: HistGradientBoostingRegressor on every feature subset (16) x 2 configs (lr .1 / 15 leaves; lr .05 / 31 leaves; 150 iterations, no early stopping) = 32 models, trained on n rows; Rashomon set from held-out MSE on an independent audit sample of n rows. Importance: permutation loss increase on audit, 3 permutations shared by all models; unused features get exactly 0. Pair (1,2) incomparable when neither strict order holds for all models in the set. n in {250, 1000, 4000, 16000}, 10 independent replicates (seeds 0..9 per case). Data-driven U estimate: min audit MSE over models not using S minus overall min.
Gate (n = 16000): incomparability rate >= .8 in A and C1, <= .2 in B and C2. Failure means SM-1's structural prediction does not describe what a practical empirical Rashomon set shows; stop SM-H1 until the mismatch is understood. No change to cases, eps or model grid after results.

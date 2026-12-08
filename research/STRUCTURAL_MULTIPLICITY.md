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

## SM-2 results — VERIFIED synthetic, gate PASSED (2026-12-07)
Code experiments/sm2_synthetic.py; raw experiments/results/sm2/{A,B,C1,C2}.json; summary experiments/results/sm2_summary.json. OMP/OpenBLAS single thread, scikit-learn 1.9.1.

| case | corr(X1,X2) | true U1 / U2 / U12 | U-hat at n=16000 | incomparable rate n=250 / 1000 / 4000 / 16000 | SM-1 | correlation rule |
|---|---|---|---|---|---|---|
| A nonlinear redundancy | 0.00 | .0004 / 0 / .356 | .0001 / .0005 / .356 | .9 / 1 / 1 / 1 | structural (correct) | not grouped (wrong) |
| B correlated, both needed | 0.90 | .4275 / .19 / - | .424 / .185 / .544 | 0 / 0 / 0 / 0 | not structural (correct) | grouped (wrong) |
| C1 near-duplicate | 0.99 | .0099 / 0 / 1 | .0102 / 0 / 1.010 | .9 / 1 / 1 / 1 | structural (correct) | grouped (correct) |
| C2 noisy proxy | 0.89 | .2 / 0 / 1 | .201 / 0 / 1.003 | 0 / 0 / 0 / 0 | not structural (correct) | grouped (wrong) |

Data-driven U estimates (min audit MSE without S minus overall min) approach the analytic values as n grows. The correlation rule misclassifies three of four cases; SM-1 classifies all four.
Limitation: B and C2 were already comparable at n = 250 (U = .19 and .2 are far above eps = .05), so the statistical side (incomparability that disappears with more data) was not exercised. Real data must include pairs near eps. The A and C1 rates at n = 250 (.9) show that small samples can also break apparent incomparability in a replicate. Constructed cases chosen to separate the rules: this demonstrates the mechanism, not prevalence.

## SM-3 — locked real-data protocol (written before running; not yet run)
Claim tested: SM-H1. Among feature pairs that look incomparable on a small training sample, the SM-1 redundancy condition predicts which stay incomparable at the full sample better than the correlation rule |rho| > 0.5.
- Data: the 15 packaged tables of PRM-2 and PRM-3 (sklearn/ISLP/statsmodels/pydataset); same targets and encodings. They were used for a different question (PRM); listed here before any SM computation on them.
- Split: 50% train pool, 50% audit; 5 seeds. Training fractions 25%, 50%, 100% of the pool (nested).
- Model set per fraction: HistGradientBoosting (2 configs as SM-2) on the full feature set, every single-feature drop, every pair drop, and 100 random subsets (seeded); squared loss (standardised target) or Brier for binary. Rashomon set: audit loss <= min + eps with eps = 2% of the audit loss of the constant model.
- Importance: permutation loss increase on audit, 3 shared permutations.
- Labels: a pair incomparable at 25% is "persistent" if also incomparable at 100%, "vanishing" otherwise.
- Predictors (from the 100% fraction only): SM-1 score = 1 if U1-hat <= eps, U2-hat <= eps and U12-hat > eps (either order), with a continuous version max(U1-hat, U2-hat) - eps for AUC; correlation rule |Spearman rho| > 0.5 with |rho| as the continuous version.
- Gate: on datasets with >= 5 pairs incomparable at 25%, SM-1 AUC >= correlation AUC + .05 in >= 70% of them, and >= 6 such datasets. Otherwise SM-H1 fails on this data.
- Known risks: persistence at 100% is a proxy for the population limit; U-hat reuses the audit split; packaged tables are small and mostly linear.

### SM-3 pre-run amendment (compute only; committed before any SM-3 number was computed)
The locked design needs about 80,000 boosting fits (6-7 hours on the 2-core environment). Changes, chosen without seeing any SM-3 output: 3 seeds instead of 5; 40 random subsets instead of 100; one boosting config (lr .1, 15 leaves, 150 iterations) instead of two; tables larger than 4,000 rows subsampled to 4,000 rows (seeded) before splitting. Labels, predictors, eps and the gate are unchanged. A dataset whose eligible pairs are all persistent or all vanishing has an undefined AUC and counts as ineligible (decided now, before results). Units for AUC are (pair, seed) cases.

## SM-3 results — gate nominally PASSED, test INVALID (circular design)
Raw experiments/results/sm3/*.json, gate experiments/results/sm3_gate.json. The run took about 13 minutes, so the compute amendment was unnecessary. Nominal outcome: 14 eligible datasets (randhie ineligible: all 108 cases persistent), SM-1 AUC beats the correlation AUC by >= .05 in 14/14, median AUC .973 vs .463.
On inspection this is a tautology, not evidence. The SM-1 score (U-hat) and the "persistent" label both come from the same 100% model set and the same audit split. If U_i-hat <= eps, the model without feature i is in that empirical Rashomon set, so the label is mechanically incomparable (Proposition 1 applied to the empirical set). The correlation baseline (median AUC .46, near chance) was also too weak to be informative. SM-3 is recorded as INVALID; it supports nothing about SM-H1.

## SM-3b — corrected protocol (written after SM-3 was seen; same datasets, so not independent of that exposure)
Fixes the circularity by computing every predictor at the small-sample stage, which is also what a practitioner would have, and the label on separate data.
- Same 15 tables, cap 4,000 rows, 3 seeds, one boosting config, 40 random subsets, eps = 2% of constant-model audit loss.
- Split: 50% train pool; the other 50% split into audit A1 and audit A2 (equal halves).
- Small stage: train on 25% of the pool; Rashomon set, importances, U-hat and the incomparable-at-25% set all use A1.
- Large stage (label only): train on 100% of the pool; Rashomon set and importances on A2. A case is persistent if the pair is incomparable here.
- Predictors, all from the small stage: SM-1 score -max(U_i-hat, U_j-hat) (higher means more structural); correlation |Spearman rho| on the 25% training subset; a stronger baseline, the minority share = fraction of Rashomon-set models (small stage) whose sign of I_i - I_j disagrees with the majority (higher means the disagreement is broad, not a few stragglers).
- Gate: on datasets with >= 5 cases and both label classes, SM-1 AUC >= max(correlation AUC, minority-share AUC) + .05 in >= 70% of eligible datasets, with >= 6 eligible. Otherwise SM-H1 fails.

## SM-3b results — VERIFIED, gate FAILED (2026-12-07)
Code experiments/sm3b_realdata.py; raw experiments/results/sm3b/*.json; gate experiments/results/sm3b_gate.json (about 5 minutes on 2 cores).
15 eligible datasets. SM-1 beats the best baseline by >= .05 in 6/15 (needed >= 70%). Median AUC: SM-1 .515, correlation .499, minority share .500. Every predictor is near chance; SM-1 ranges from .125 (diabetes) to 1.0 (Computers, 10 cases).
Decision: SM-H1 FAILS as a practical diagnostic on these tables. A small-sample estimate of dispensability does not predict which incomparable pairs stay incomparable at four times the data. SM-1 (the population statement) and SM-2 (the constructed mechanism) stand; the claim that they yield a useful real-data diagnostic is rejected here.

EXPLORATORY reading after the gate (experiments/sm3b_noise_check.py, results/sm3b_noise_check.json):
- Most features are individually dispensable at this eps: 57-100% of features have small-stage U-hat <= eps (median about 0.67). The SM-1 score saturates and ties, so it cannot rank cases. On these tables, incomparability mostly comes from many weak features, not from redundant pairs.
- Small-stage U-hat error is comparable to eps: median |U(25%) - U(100%)| / eps is 0.15-2.12 (median about 0.64).
- Rashomon sets are small (2-119 models at the small stage; median about 7) and change size between stages, so the persistence labels are noisy.
Same lesson as RC and PRM-3: the diagnostic needs estimation error well below eps and Rashomon sets large enough for stable labels. Packaged textbook tables provide neither.
Next: no further SM variant on these tables. Resume only with data where redundant sensor groups are known to exist (for example manufacturing data with duplicated physical measurements) and samples are large enough that U-hat error << eps.

## SM-4 — locked protocol: is the SM-3b failure label noise or a real miss? (2026-12-08, before running)
SM-3b cannot tell whether its labels are reproducible. SM-4 measures that ceiling and re-tests SM-1 where estimation error is smaller, without circularity.
- Same 15 tables, cap 4,000 rows, 3 seeds, model set as SM-3b (full, every single and pair drop, 40 random subsets; one boosting config), eps = 2% of constant-model audit loss.
- Per seed: split the rows into two disjoint halves A and B; inside each half, 50% train / 50% audit. Run the SM-3b stage on A and on B independently (same subsets, independent data).
- Q1 reliability: Cohen's kappa between A and B on "pair incomparable" over all pairs, pooled across seeds per dataset. Reading fixed now: median kappa < .4 means labels are dominated by sampling noise (the SM-3b failure says little about SM-1); > .6 means labels are reproducible (the SM-3b failure is substantive); in between is ambiguous.
- Q2 cross-half test: predict "incomparable in B" for every pair with scores from A only. SM-1 score -max(U_i, U_j) from A; baselines |Spearman rho| on A's training rows and A's minority share (which encodes A's own incomparability, i.e. plain test-retest). Gate: SM-1 AUC >= max(baselines) + .05 in >= 70% of datasets with both classes and >= 5 pairs, with >= 6 such datasets.
- Decision: Q1 low and Q2 fails, no conclusion about SM-1 is possible on these tables (data too small). Q1 high and Q2 fails, SM-1 does not explain real-data incomparability: close SM. Q2 passes, SM-1 adds information beyond test-retest: write up as the main SM result.

## SM-4 results — VERIFIED; Q1 low, Q2 failed narrowly (2026-12-08)
Code experiments/sm4_reliability.py; raw experiments/results/sm4/*.json; gate experiments/results/sm4_gate.json (about 6 minutes).
- Q1 reliability: median Cohen's kappa between independent halves .21 (range -.12 to 1.0; Diamond 1.0, credit .81, Computers .62, the rest <= .40). LOW: at these sample sizes the incomparable label is mostly sampling noise.
- Q2 cross-half: SM-1 beats max(correlation, retest) by >= .05 in 10/15 datasets (needed >= 70%, i.e. 11). Median AUC SM-1 .726, correlation .478, retest .511. FAILED by one dataset.
- Decision under the locked table (Q1 low, Q2 failed): no conclusion about SM-1 is possible on these tables. SM-3b's failure is therefore not evidence against SM-1 either.

EXPLORATORY after the gate (experiments/sm4_tie_check.py, results/sm4_tie_check.json):
- 50.6% of pairs labelled incomparable in half B are tie-driven: no model orders the pair in one direction because importances are equal (often both 0). The strict-consensus label mixes ties among irrelevant features with genuine order reversals. The SM-1 score -max(U_i, U_j) rewards "both dispensable", which also covers irrelevant pairs, so part of its Q2 advantage is tie detection, not redundancy (Diamond: 135 tie cases, AUC 1.0).
- Reversal-only analysis (tie cases removed): median AUC SM-1 .63 vs retest .56; SM-1 ahead by >= .05 in 9/15. A weak signal that dispensability from one half predicts reversals in the other better than the half's own label; not a confirmed result.
Measurement lesson for any future SM or Rashomon-consensus test: use a three-state label (consensus / tie within a tolerance band / reversal) and score redundancy with U_ij as Corollary 2 requires, not -max(U_i, U_j) alone.

## SM status (2026-12-08)
SM-1 (population statement) and SM-2 (constructed mechanism) stand. Every real-data test on the 15 packaged tables is either invalid (SM-3), failed (SM-3b) or inconclusive because labels are unreliable (SM-4). These tables cannot decide SM-H1. Resume only with larger data that has known redundant measurement groups (for example multi-sensor process or environmental monitoring data), with the three-state label and the U_ij-based score fixed in a new locked protocol before running.

## SM-5 — population pairwise consensus = trust-region problem (DERIVED + exact numerical check, 2026-12-08)
Pivot inside the SM question: replace noisy-label prediction (SM-3/3b/4) by an exact population characterisation plus an inference procedure that can be validated where the truth is known.

Setting: squared loss; F = all square-integrable functions of X (rich class); m = E[Y | X]; ||.|| is the L2(P_X) norm. Model importance is the conditional (LOCO-type) one, I_k(f) = ||f - E[f | X_{-k}]||^2 = ||P_k f||^2 with P_k = I - E[. | X_{-k}] an orthogonal projection.
1. R(f) = R* + ||f - m||^2, so the population eps-Rashomon set is the ball B(m, sqrt(eps)). CLASSICAL.
2. U_k (SM-1 dispensability) = ||P_k m||^2 = I_k(m): dispensability equals the Bayes model's own conditional importance. Williamson et al. (JASA 2023) estimate it efficiently with confidence intervals.
3. "i more important than j" is a consensus claim in B iff v* = min_{||g||^2 <= eps} q(m + g) > 0, with q(f) = <f, A f> and A = P_i - P_j. This is a trust-region subproblem; A is a difference of two orthogonal projections, so its spectrum lies in [-1, 1] (two-subspace theory). Exact and necessary-and-sufficient, given m and the conditional expectations.
4. Explicit sandwich, with D = I_i(m) - I_j(m) and a = ||(P_i - P_j) m||:
   consensus if D > eps + 2 sqrt(eps) a;  no consensus if D <= 2 sqrt(eps) a - eps <A u, u> (u = A m / ||A m||, so D <= 2 sqrt(eps) a - eps suffices); no consensus if D <= eps whenever A has eigenvalue -1. The undecided band has width at most 2 eps; inside it the TRS must be solved.
5. Exact duplicates: if X_j is a function of X_{-j}, then P_j = 0 and I_j(f) = 0 for every f. Under conditional importance, redundancy shows up as ties, never as reversals; under marginal (permutation, interventional SHAP) importance the same redundancy shows up as arbitrary reversals. This matches the SM-4 tie observation and says the "structural multiplicity" a practitioner sees depends on the importance definition.
6. Inference procedure (proposed, not yet validated): estimate D and a^2 = I_i(m) + I_j(m) - 2 <P_i m, P_j m> with cross-fitted debiased estimators and simultaneous confidence bounds. Report "consensus" if LCB(D) > eps + 2 sqrt(eps) UCB(a); "structural no-consensus" if UCB(D) <= 2 sqrt(eps) LCB(a) - eps; otherwise "undetermined at this n" (more data may decide; the 2-eps band never decides by bounds alone). This is the statistical-vs-structural diagnostic D asked for, with error control inherited from the confidence bounds.

Numerical check (VERIFIED, exact; experiments/sm5_trs_check.py): discrete X with finite support (3 features, 2x3x3 levels, random pmf and m; one third with an exact duplicate), 900 pair instances, eps uniform in [.01, .5] x ||m||^2. All of 1-5 hold to 1e-9: U_k = I_k(m); spectrum of A in [-1, 1]; lower bound <= exact TRS value <= upper bounds; duplicates get I = 0. In these random instances 1.2% of pairs are consensus, 98.8% are decided "no consensus" by the upper bound, 0.4% fall in the undecided band; band width / eps median 1.00, max 1.92.
Prior art and novelty: Laberge et al. (JMLR 2023) use trust-region problems for consensus in finite-dimensional linear/additive Rashomon sets built from empirical loss. The population nonparametric version with conditional importance, the exact-duplicate tie result and the inference procedure were not found in the sources read so far (novelty unverified). Ingredients are classical: trust-region subproblem, two-projection spectral theory, Williamson-type importance inference.
Limits: rich-class population set (practical model classes are smaller); conditional importance only (SHAP and permutation importance are marginal by default); the cross term <P_i m, P_j m> needs nuisance estimates of E[m | X_{-i}] and E[m | X_{-j}].
Next (needs a locked protocol before running): simulation study of procedure 6 on designs with known m: false-consensus rate <= alpha, power to declare consensus and structural no-consensus, and the share undetermined as n grows.

## SM-6 — locked simulation protocol for the three-way procedure (2026-12-08, before running)
Procedure (refines SM-5 item 6). Direction "i over j" is certified to FAIL if any of: UCB(D) <= 0 (fails at m itself); UCB(I_i) <= eps (the model m_{-i} = E[m | X_{-i}] is in the set and gives I_i = 0, SM-1); UCB(D) <= 2 sqrt(eps) LCB(a) - eps (SM-5 sandwich). It is certified to HOLD (consensus) if LCB(D) > eps + 2 sqrt(eps) UCB(a). "j over i" uses -D and I_j. A pair is reported as consensus (one direction holds), incomparable (both directions certified to fail) or undetermined. The SM-5 sandwich alone misses near-duplicates (a is tiny there), hence the I_i <= eps rule.
Estimators (2-fold cross-fitting; nuisance regressions are degree-2 polynomial least squares, correctly specified for all designs below, so this tests the inference logic, not nuisance learning):
- I_k: mean of (Y - m_{-k})^2 - (Y - m)^2; D: mean of (Y - m_{-i})^2 - (Y - m_{-j})^2 (plug-ins are first-order insensitive because m, m_{-k} are risk minimisers).
- a^2 = E[(m_{-j} - m_{-i})^2]: one-step estimator, plug-in plus 2 (m_{-j} - r_j)(Y - m_{-j}) + 2 (m_{-i} - r_i)(Y - m_{-i}), with r_j = E[m_{-i} | X_{-j}] and r_i = E[m_{-j} | X_{-i}] estimated by regressing the fitted functions.
- One-sided bounds from influence-function standard errors at level alpha/4 each (alpha = .05, z = 2.241, Bonferroni over D, a, I_i, I_j); a bounds are square roots of clipped a^2 bounds.
Designs: X ~ N(0, I_5) unless stated, noise N(0,1), eps = 0.04 absolute, pair (X1, X2).
- D1 independent, consensus: Y = 2 X1 + X2 + e. I1 = 4, I2 = 1, D = 3, a^2 = 5. Truth: consensus 1 over 2 (3 > .04 + .4 sqrt 5 = .934).
- D2 near-duplicate: X2 = X1 + .1 Z, Y = X1 + X3 + e. I1 = .0099, I2 = 0. Truth: incomparable (both I <= eps).
- D3 correlated, both needed: corr(X1,X2) = .9, Y = 1.5 X1 - X2 + X3 + e. I1 = .4275, I2 = .19, D = .2375, a^2 = .1045. Truth: consensus 1 over 2 (.2375 > .04 + .4 x .3233 = .169; margin .069).
- D4 nonlinear exact redundancy, corr 0: X2 = |X1|, Y = X1^2 + X3 + e. I1 = I2 = 0. Truth: incomparable (tie).
n in {250, 1000, 4000, 16000}; 200 replicates per design and n. True values above are analytic; the script also checks them by Monte Carlo (10^6 draws).
Gate: G1 validity: false consensus (any consensus in D2 or D4, or the wrong direction in D1 or D3) <= .08 in every cell; false incomparable (in D1 or D3) <= .08 in every cell (.05 plus two binomial standard errors). G2 power: at n = 16000 the correct decision rate is >= .8 in all four designs, and the undetermined rate does not increase with n by more than .05 between consecutive n. Fail G1: the procedure is not valid as specified. Pass G1, fail G2: valid but underpowered, report where.

## SM-6 results — VERIFIED simulation; G1 and G2 PASSED (2026-12-08)
Code experiments/sm6_procedure_sim.py; output experiments/results/sm6_sim.json (about 3 minutes). Analytic truths confirmed by Monte Carlo (10^6 draws) before the run.

| design | truth | n=250 | n=1000 | n=4000 | n=16000 |
|---|---|---|---|---|---|
| D1 independent | 1 over 2 | .985 correct / .015 undetermined | 1.0 | 1.0 | 1.0 |
| D2 near-duplicate | incomparable | .55 / .45 | .96 / .04 | 1.0 | 1.0 |
| D3 corr .9, both needed | 1 over 2 | .165 / .835 | .575 / .425 | 1.0 | 1.0 |
| D4 nonlinear exact redundancy, corr 0 | incomparable | .465 / .50, false consensus .035 | 1.0 | 1.0 | 1.0 |

No false incomparable in any cell; the largest false-consensus rate is .035 (D4, n = 250). Undetermined shrinks with n in every design. D3 shows the procedure certifying a consensus between features correlated at .9, where the correlation-threshold rule would group them; D4 certifies structural incomparability for an uncorrelated, nonlinearly redundant pair.

Weakness found on review (recorded, not hidden): the component confidence bounds are invalid at a true importance of 0. Two-sided coverage, nominal .975: .59-.73 for I1, I2, a^2 in D4 and .645 for I2 in D2 at every n (D2's I1 = .0099 moves from .605 at n = 250 to .98 at n = 16000). This is the known non-regularity of importance inference at the null. Decisions stayed valid here because the errors at 0 only make "I <= eps" easier to certify, which is true when I = 0. D coverage in D4 is .86-.89, and false consensus there stays below .04 only because of the eps margin.
Untested and needed before any claim beyond this simulation: (1) boundary-stress designs (truth consensus with margin near 0, truth incomparable decided only by the sandwich or the 2-eps band); (2) misspecified or machine-learning nuisance (boosting), where cross-fitting rate conditions matter; (3) more features and pairs (multiplicity across pairs: Bonferroni over pairs not yet applied); (4) a real dataset with large n and known redundant measurements.
Status: SM-5 theory plus SM-6 procedure is the first SM result that passes a locked test. Novelty still unverified; correctly specified nuisance only.

## SM-7 — locked stress protocol for the SM-6 procedure (2026-12-08, before running)
Purpose: the three SM-6 gaps that block any claim: (1) boundary designs, (2) machine-learning nuisance, (3) many pairs. Procedure and estimators exactly as SM-6 unless stated.

Exact truth for independent features (DERIVED). If X_1..X_p are independent, L2(P_X) splits into Hoeffding subspaces H_S; P_k projects onto the sum of H_S with k in S, so A = P_i - P_j is +1 on S containing i but not j, -1 on S containing j but not i, 0 elsewhere. For m = sum_k b_k X_k (b_k >= 0), the best perturbation shrinks b_i X_i and grows b_j X_j along themselves (Cauchy-Schwarz), so
v*(i over j) = min over s_i^2 + s_j^2 = eps of (b_i - s_i)^2 - (b_j + s_j)^2, computed on a 2x10^5 grid. Truth: consensus iff v* > 0. (I_k = b_k^2, D = b_i^2 - b_j^2, a^2 = b_i^2 + b_j^2.)

Designs (eps = .04, X ~ N(0, I_p), noise N(0,1), Y = sum b_k X_k + e, pair (1,2), p = 5):
- B1 consensus inside the 2-eps band: b = (1.2959, 1), v* = +.030, D = .679 < hold threshold .695. Correct population answer is consensus, but the sandwich cannot certify it: "undetermined" is the expected output; any "incomparable" is a false incomparable.
- B2 no-consensus inside the band: b = (1.2696, 1), v* = -.030, D = .612 (band .6065-.6865). Any consensus is false.
- B4 hardest false-consensus case: b = (1.2807, 1), v* = -.005, D = .640, hold threshold .690.
- B3 incomparable only through the sandwich (D > 0, both I > eps): b = (1, .98), v*(1>2) = -.525, v*(2>1) = -.606.
- M1 many pairs: p = 6, b = (1.6, 1.4, 1, 1, .5, 0), all 15 pairs. Truths from v*: (1,2) and (3,4) incomparable, all other pairs consensus for the larger coefficient; (5,6) margin v* = .09 with D = .25 vs hold threshold .24. Simultaneous bounds over K = 36 quantities (6 I_k, 15 D, 15 a^2): z = Phi^{-1}(1 - alpha / (2K)) = 3.197.
Nuisance arms:
- POLY: degree-2 polynomial least squares (correct for every design), for B1-B4 and M1.
- HGB: sklearn HistGradientBoostingRegressor (max_iter 300, early stopping on, default otherwise) for m, m_{-k} and the r regressions, 2-fold cross-fitting, for D1-D4 (SM-6 designs) and B1-B4. Not correctly specified; tests the cross-fitting rate conditions in practice.
n in {250, 1000, 4000, 16000}; 200 replicates per cell.
Gate:
- G1 validity: in every cell of every arm, false consensus <= .08 and false incomparable <= .08 (single pair); in M1, the family-wise rate of any false consensus or false incomparable over the 15 pairs <= .08.
- G2 power with ML nuisance: HGB arm, correct decision rate >= .8 at n = 16000 for D1-D4.
- Reported, not gated: undetermined rates in B1-B4; M1 share of correct pair decisions; two-sided coverage of each component.
Reading: G1 fails only in the HGB arm -> the procedure is valid only with well-specified or fast nuisance; recorded as a limitation, not patched after the fact. G1 fails in the POLY arm -> the SM-6 procedure is invalid near the boundary, and SM-6's VERIFIED status is restricted to its four designs.

## SM-7 results — VERIFIED simulation; G1 and G2 PASSED (2026-12-08)
Code experiments/sm7_stress_sim.py; per-job output experiments/results/sm7/; merged experiments/results/sm7_sim.json (about 45 minutes on 2 cores).

No false consensus or false incomparable above .045 in any cell of either arm (limit .08); M1 family-wise error 0 in every n.

| design (truth) | arm | n=250 | n=1000 | n=4000 | n=16000 |
|---|---|---|---|---|---|
| B1 consensus inside band | POLY / HGB | undetermined .98 / .97 | .99 / .96 | 1.0 / .98 | 1.0 / 1.0 |
| B2 no-consensus inside band | POLY / HGB | false consensus .010 / .010 | 0 / 0 | 0 / 0 | 0 / 0 |
| B4 v* = -.005 | POLY / HGB | false consensus .005 / .015 | 0 / .020 | 0 / .005 | 0 / 0 |
| B3 incomparable via sandwich | POLY / HGB | correct 0 / 0 | .90 / .69 | 1.0 / 1.0 | 1.0 / 1.0 |
| D1 | HGB | .96 | 1.0 | 1.0 | 1.0 |
| D2 | HGB | .04 | .26 | .93 | 1.0 |
| D3 | HGB | .04 | .56 | 1.0 | 1.0 |
| D4 | HGB | 0 (false consensus .045) | 0 (.015) | 0 (.020) | .87 |
| M1, 15 pairs, share of pairs correct | POLY | .37 | .60 | .78 | .92 |

Reading:
- Validity held at the band edges and with boosted nuisance. Inside the 2-eps band the procedure says "undetermined" at every n, as SM-5 predicts; B1 shows the price: a true consensus inside the band is never certified, even at n = 16000. This is a property of the sandwich, not of the data: closing it needs the TRS itself, not bounds.
- Boosting costs power, most for nonlinear exact redundancy (D4: correct only at n = 16000, .87, versus 1.0 at n = 1000 with polynomial nuisance in SM-6) and for near-duplicates (D2).
- M1: Bonferroni over 36 quantities keeps family-wise error at 0 but is conservative; correct share grows from .37 to .92.
Limits: B and M1 designs are independent Gaussian linear models (needed for exact truth); correlated boundary designs and real data remain untested. HGB passes here with smooth low-dimensional signals; no claim for high-dimensional or rough m.

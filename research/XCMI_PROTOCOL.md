# XCMI-1 — Pilot: is a CMI bound on the explanation generalization gap non-vacuous?

Status: **LOCKED before any run** (this commit). Labels: CLASSICAL / DERIVED / HYPOTHESIS.

## Question
Feature importance computed on training data differs from its population value
(sklearn warns about this; no quantitative bound found in the prior-art check, see
`research/STRUCTURAL_MULTIPLICITY.md` / doc tab). The supersample CMI framework
(Steinke & Zakynthinou 2020; ld-CMI, Wang & Mao 2023) bounds the expected gap of
*any* bounded per-sample function of the output. RashomonGB (Hsu et al., NeurIPS 2024)
uses I(S;H) only for the Rashomon radius, never for explanations.
Before investing in theory we check whether the bound is numerically useful.

## Setup
* Per-sample LOCO importance (DERIVED, standard): the output is
  W = (f, f_{-1}, …, f_{-p}), all trained on the training half;
  φ_k(W, z) = ℓ_B(f_{-k}(x), y) − ℓ_B(f(x), y), with clipped squared loss
  ℓ_B = min((y−ŷ)², B), y standardized, B = 99th percentile of y² in the population.
  So φ_k ∈ [−B, B].
* Supersample Z̃ ∈ Z^{n×2}, mask U ∈ {0,1}^n iid Bernoulli(1/2); train on Z̃_{i,U_i}.
  Δ_{i,k} = φ_k(W, Z̃_{i,1}) − φ_k(W, Z̃_{i,0}).
* Gap_k = E[ mean_test φ_k − mean_train φ_k ] (importance generalization gap).
* Bound (CLASSICAL, ld-CMI form, unconditional, symmetrised over i):
  |Gap_k| ≤ M · sqrt(2 · I(Δ_{1,k}; U_1)), with M = sup|Δ| = 2B.
  (sΔ with Rademacher s independent of Δ is M-sub-Gaussian; Donsker–Varadhan.)
* I(Δ;U) estimator: pool (Δ_{i,k}, U_i) over i and draws; 16 quantile bins of Δ;
  plug-in MI with Miller–Madow correction, floored at 0, nats.
  CI by bootstrap over draws (200 resamples).

## Data (population → supersample)
| id | population | n (per column) | p |
|---|---|---|---|
| S1 | y = x1 + .5x2 + .5x3 + N(0,1); corr(x2,x3)=.9; x4–x6 noise | 500 | 6 |
| S2 | y = sin(2x1) + x2·x3 + N(0,1); x4–x6 noise | 500 | 6 |
| S3 | y ⟂ X (pure noise), p = 6 | 500 | 6 |
| R1 | sklearn diabetes, rows drawn with replacement (empirical population) | 200 | 10 |
| R2 | ISLP Bikeshare (California housing needs a blocked download; swapped before any run): fixed 2000-row subsample, y = log1p(bikers), features hr, mnth (codes), weekday, workingday, temp, atemp, hum, windspeed; with replacement | 500 | 8 |
40 supersample draws per dataset, one mask each.

## Model families (all HistGradientBoosting, max_iter 200, 15 leaves, lr .1, no early stop, max_features .7)
* A1: single model (one seed).
* A2: average of 5 seeds (same data).
* A3: average of 5 bootstrap-trained models (bagging; Gibbs/Rashomon-style averaging proxy).
Each of f and every f_{-k} is built the same way.

## Primary gate (kill criterion)
Cells = (dataset, family, feature) with |Gap̂_k| > 2·SE (SE over draws).
Ratio = Bound̂ / |Gap̂|, Bound̂ with M = 2B.
* **PASS** (non-vacuous): median ratio ≤ 10.
* **KILL**: median ratio > 10 → close the xCMI line (record as REJECTED for practice).
* If fewer than 5 qualifying cells: INCONCLUSIVE.

## Validity check (must hold, else estimator bug)
Bound̂ (upper CI) ≥ |Gap̂| (lower CI) in every cell. Any violation is reported first.

## Secondary (reported, not gated)
* Ratio with M̂ = empirical 99.9% quantile of |Δ| (data-dependent, not rigorous).
* H3 (HYPOTHESIS): A3 reduces both I(Δ;U) and |Gap| relative to A1.
  Note: A2 removes algorithmic noise, which can *raise* I(Δ;U); no prediction for A2.
* Rank agreement (Kendall τ) between mean train and mean test importance.

## Evaluator checks (before reading the gate)
* Null check: MI estimate with U permuted within draws must be ≈ 0 (report max over cells).
* Known-answer check: synthetic Δ = U·c + noise with closed-form-free but monotone signal;
  estimator must increase with c (report). Bug in either → results invalid, fix, rerun.

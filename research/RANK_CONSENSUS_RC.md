# RC1–RC26: exploratory squared-SHAP rank-collapse research (2026-12-07)

**Disposition: SUSPENDED — no active manuscript.** Archive the exploratory work at the user's request. Earlier locked negative gates are unchanged. No independent real-data need, novelty, or confirmatory superiority established. Results below are scoped to the synthetic fixtures, not causal claims or universal finite-sample guarantees.

## Target and scope

Independent Rademacher inputs, squared loss relative to a Bayes reference and full L2 perturbations; squared global SHAP importance J_i = sum of ANOVA energies V_S / |S|^2 over S containing i. For a directed pair, rho_ij is the infimum excess risk at which J_i <= J_j. Exclusive order-specific energy vectors a,b suffice for this quadratic threshold (M7–M8); with z=(sqrt(a),sqrt(b)), rho is squared Euclidean distance to the closed cone with nonpositive weighted quadratic contrast. Do not equate posterior probability over unknown reference functions with the fraction of models in a Rashomon set.

## Evidence and decisions

| ID | Type | Result / limitation |
|---|---|---|
| RC1–4 | CLASSICAL / DERIVED | Pair threshold, distance stability, exclusive ANOVA compression, covariance pick-freeze generating function. No new solver; prior-art overlap. |
| RC5 | VERIFIED exploratory | Scalar dual / hard-case oracle; compressed and direct exclusive energy calculation. |
| RC6–8 | VERIFIED exploratory / REJECTED | MLP and statistical rank correction, active design, covariance score and denoising: weak or nonrobust gains, high false consensus or weak OOD accuracy. |
| RC9–10 | DERIVED / exploratory | Flip derivative isolates variable energy; exclusive residual mass allocated at extreme orders gives partial-information threshold bounds. |
| RC11–13 | exploratory | Finite-sample energy intervals and adaptive allocation; global range limits power. MoM scale-sensitive improvement observed, but RC13 multiplicity issue below. |
| RC14 | exploratory | Quadratic control variate reduced local energy MAE, not final threshold MAE. |
| RC15 | exploratory | Parity splits degrees 1 and 2 of exclusive derivative when original degree <=3. Fit-all Ridge beat residual control variate for threshold estimation. |
| RC16 | DERIVED / exploratory | Distance-to-cone is 1-Lipschitz; centered local surrogate residual norm bounds threshold square root error. Independent residual upper bound requires known degree/moment condition. Positive synthetic certification yield, not validated universal certification. |
| RC17–19 | exploratory | Sparse global regression is strong; dense polynomial local learning improves over random-query global baseline; general ReLU/Tanh kernel experiment reverses advantage. |
| RC20 | DERIVED / exploratory | For fixed linear measurements y=Phi beta, all-beta quadratic contrast identification iff ker(Phi) subset ker(D); rank lower bound is necessary, not sufficient for attainable query design. Same-transcript projections cannot increase information. |
| RC21 | exploratory | Matched structured transcript: global Ridge slightly better threshold MAE than local Ridge; local fitting faster in unoptimized implementation. Structured acquisition is a substantial confound in earlier comparisons. |
| RC22 | CLASSICAL / exploratory | ANOVA kernel and restricted quadratic forms calculate identical Ridge energies without explicit coefficient expansion. Strong classical baseline invalidates generic computational novelty claim. Timing excludes query/threshold computation. |
| RC23 | exploratory | Fixed explanation-trained kernel modestly improves over prediction-trained kernel on matched tasks, not uniform kernel on high-order OOD. |
| RC24 | REJECTED exploratory | Adaptive Ridge kernel selector loses to empirical Bayes on both OOD shifts; IID difference unclear. |
| RC25 | CLASSICAL / exploratory | Gaussian coefficient posterior, trace correction and MC posterior median. Median near trace MAE; rank accuracy under high-order shift near chance. Credible intervals are not frequentist certificates. |
| RC26 | HYPOTHESIS / exploratory | Amortized posterior consensus probability, Brier score and monotone-in-budget curve; see summary below. No strong-comparator victory or independent calibration validation. |

## RC26 preliminary result (unreported in interrupted chat; saved local execution)

240 matched synthetic training functions, 300 independent test functions (100 per matched/high/low), 12 variables, degree <=3, 48/96 queries, noise SD .05, six directed pairs and seven loss caps. HistGradientBoostingRegressor trained on MC128 labels; MC512 teacher at test. Same known-prior posterior features are available to Gaussian approximation. Per-function average Brier loss:

| Mode | MC512 | MC32 | Gaussian | Trace hard | Learned |
|---|---:|---:|---:|---:|---:|
| matched | .1588073 | .1628971 | .1600224 | .2376190 | .1590754 |
| high | .1560474 | .1580429 | .1569602 | .2414286 | .1558253 |
| low | .1034520 | .1061368 | .1061138 | .1450000 | .1021112 |

MC512 sampling/solver ~14.6–14.8 ms vs learned prediction ~1.52–1.57 ms, excluding shared posterior/feature construction and training-label generation; no end-to-end speedup claim. Finite MC teacher noise; OOD prior misspecification; Brier differences small, no statistical inference or independent test gate. The full RC26 raw JSON (387970 bytes; Git blob SHA 4b90044bb558b65e3324c537e1695a3721a48998) remains in the accompanying local archive; transfer not available in this commit. Source is archived and summary above transcribed from actual local output.

## Reproducibility and limitations

Original code and raw results RC5–RC25 plus RC26 source in ../experiments/rank_consensus_rc/. These are exploratory snapshots, not production APIs. All 23 Python scripts compiled and all 22 local JSON files parsed; no full replay was performed during archival. Transferred source/results verified against local Git blob hashes. Some scripts write to /mnt/data, others next to the script, and some import or execute definitions from sibling files. Run in an isolated writable workspace with /mnt/data available, preserve sibling filenames and recorded output files, and use Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 (archival runtime; original individual runs not independently environment-pinned). Set BLAS threads explicitly for timing. RC25 vectorized radius assumes a generic root; do not rely on it for exact zero-negative-top-energy hard cases without checking the RC5 oracle.

**RC13 correction required:** ci() may use both MoM upper/lower residual bounds and a Chernoff upper bound plus two mean tails (up to five one-sided events per direction); the recorded delta = alpha/(8*K*len(budgets)) accounts for four per direction. Do not claim nominal simultaneous coverage until the union allocation is corrected (e.g. denominator 10*K*len(budgets)) and replayed. Preserve raw results rather than silently change them. Audit other certification assumptions separately.

## Next decision gate

Stop routine synthetic retuning. Before any manuscript activation, identify independently specified decision need or substantive open claim, nearest strong prior method and its demonstrated failure, matched real evidence, and a locked independent test. If a justified repeated-query use case emerges, compare calibrated amortized consensus with optimized posterior sampling, analytic/moment approximations and empirical Bayes under end-to-end costs, including amortization and prior shift. No novelty or venue-readiness claim.

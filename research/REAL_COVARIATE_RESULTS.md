# Real-covariate pilot v4.2 — negative gate
Protocol committed before outcome analysis: bb23af8e66d68344180ad95b60fe1208cf07058f. Actual local Python execution with sklearn 1.8.0 / NumPy 2.3.5; script experiments/real_covariate_pilot.py. Dataset documentation https://scikit-learn.org/1.8/modules/generated/sklearn.datasets.load_diabetes.html and conditional replacement context https://link.springer.com/article/10.1007/s11222-021-10057-z (retrieved documentation/search excerpts, not new theorem-level audit).
All 16 cells occupied in every test fold; minimum cell count 1 or 2. Train-only medians, train outcome standardization and train-only dictionary construction. Test cell means define a descriptive empirical law, NOT known true population means. Its full saturated optimum is in-sample on each test fold; prediction MSE separately uses training-fitted coefficients on test observations. No data leakage into the fitted models from test outcomes. Do not confuse these two quantities. The semi-synthetic arm uses fitted additive mean as known truth by construction on test empirical X law.

## Outcomes [VERIFIED]
|fold|additive test MSE|completion|pairwise|saturated|actual empirical additive gap|
|---:|---:|---:|---:|---:|---:|
|1|.556125|.563482|.571510|.581169|.079413|
|2|.920337|.925888|.964961|.947762|.092048|
|3|.646829|.638719|.623448|.621057|.090122|
|4|.453345|.464775|.464478|.485178|.035696|
|5|.478820|.486291|.481143|.502638|.060612|
|unweighted fold mean|.611091|.615831|.621108|.627561|—|

Every fold has ranks 5,9,11,16 for additive, completion, pairwise, saturated. All queries at all budgets recorded as compact verdict strings in experiments/results/real_covariate_v42_verdicts.csv: six positions age>bmi, age>bp, age>s5, bmi>bp, bmi>s5, bp>s5; P/N strict positive/negative consensus, C both strict signs possible, B boundary, - empty class. The script regenerates full numerical JSON (local executed output SHA256 231f8b244743c1619f5f7033350a07f651a3ccedffb8b90adc429ba58843e8f5; 175663 bytes; full JSON not uploaded to repo). Script local SHA256 b7428d0602e2601b68b79a69470ca53fd2561bbeccc1bfd6e493b30d401f96d1. 240 pair/budget/fold/arm queries; all full SVD intervals match the direct reduced-mean formula, all feasible intervals contained in full intervals, completion endpoint error never exceeds additive error (nested classes, not learned inference quality).
|arm|budget|additive feasible of 30|restricted consensus/full conflict|completion finds conflict|mean endpoint-gap recovery on failures|
|---|---|---:|---:|---:|---:|
|actual|.05|6|2|0|.169446|
|actual|.10|30|13|8|.311741|
|actual|.20|30|5|1|.269512|
|actual|gap+.05|30|6|2|.289850|
|semi|.05|30|1|0|.069854|
|semi|.10|30|2|0|.096383|
|semi|.20|30|0|0|NA|
|semi|gap+.05|30|1|0|.069854|

At .10 on actual labels, pairwise class resolves 12/13 apparent conflicts vs 8/13 completion. Different dimensions, not a matched-budget method comparison. On the known additive mean arm, training-X-only completion does not recover the two missed conflicts and recovers only ~9.64% of their endpoint gap. The direct reduced regression train-label plug-in using held-out center score and norm has mean absolute lower endpoint discrepancy .102674 vs held-out actual-label empirical oracle at .10 (30 queries). Neither is population ground truth; no confidence interval, no matched learned-method advantage. The mean predictive MSE ordering is descriptive, not statistically significant evidence. Four-feature binarization, small conditional cells, overlapping training folds, and the data-dependent diagnostic gap+.05 limit external validity.

## Locked gate [REJECTED]
No query meets all three real-label criteria at .10 in even one fold; additive fitted MSE criterion holds all five folds, but only fold 4 has empirical additive approximation gap <=.05 and there are no missed conflicts at .10 there. Thus no pair meets requirement of 3/5 folds. The 13 apparent failures at .10 are not evidence of exact population predictive adequacy: they coexist with >.05 empirical approximation gap and may reflect noise in sparse held-out cells. No retuning. This pilot is not a full real-world application or a new practical inferential procedure. Prior v2.5/v2.8 gates remain binding. No independent checkout/full CI, no new theorem or established novelty. Stop empirical sweep absent a concrete external requirement and independent larger dataset with meaningful matched target; preserve B1–B25 and diagnostic tools. No TOP conference readiness.

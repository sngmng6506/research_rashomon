# PRM-2 — results of the locked held-out audit (2026-12-07)

Protocol: [PRM2_PROTOCOL](PRM2_PROTOCOL.md), committed (f40a377) before any PRM-2 number was computed. Code: [prm2_heldout_audit.py](../experiments/prm2_heldout_audit.py), gate evaluation [prm2_gate.py](../experiments/prm2_gate.py). Raw per-split output [prm2_heldout.json](../experiments/results/prm2_heldout.json) (sha256 b9a7a101…, identical on rerun), gate summary [prm2_gate.json](../experiments/results/prm2_gate.json). Command: `OPENBLAS_NUM_THREADS=1 python3 experiments/prm2_heldout_audit.py > experiments/results/prm2_heldout.json && python3 experiments/prm2_gate.py > experiments/results/prm2_gate.json`. Environment: numpy 2.5.3, scikit-learn 1.9.1, ISLP and statsmodels from pip on 2026-12-07; dataset content hashes are stored in the raw JSON.

Evaluator checks passed before the gate was read: closed-form model reliance equal to brute-force enumeration of all ordered swaps (20 random fixtures, atol 1e-12); Pareto fixture; zero importance for the empty model; risk minimiser in every Pareto set.

## Primary result (eps = .05) — VERIFIED, gate FAILED (G1 and G2)
Per-dataset mean false-consensus ratio (FCR) over splits with at least one Pareto claim; mean |R|, mean |Pareto| = k.

| dataset | p | mean R | k | Pareto FCR | Top-k FCR | Random-k FCR | splits with a false Pareto claim |
|---|---|---|---|---|---|---|---|
| diabetes (not in gate) | 10 | 78.2 | 3.8 | .305 | .488 | .298 | 9/10 |
| boston | 12 | 61.1 | 4.2 | .307 | .432 | .255 | 10/10 |
| auto | 8 | 20.0 | 3.5 | .089 | .246 | .097 | 7/10 |
| carseats | 11 | 15.2 | 2.7 | .006 | .025 | .022 | 2/10 |
| credit | 11 | 150.7 | 5.7 | .109 | .339 | .074 | 4/10 |
| fair | 8 | 232.7 | 5.0 | .918 (7 splits) | .917 | .787 | 7/10 |
| randhie | 9 | 382.3 | 8.0 | .988 | .980 | .933 | 10/10 |

- G1 (median Pareto FCR >= .25 and >= 4/6 datasets with false claims in >= 5/10 splits): median .208, 4/6 datasets. FAILED on the median.
- G2 (Pareto exceeds Random-k and Top-k by >= .10 in >= 4/6): Pareto minus Random-k exceeds .10 only for fair and randhie; Pareto minus Top-k is never positive by .10. FAILED.

Decision under the locked rule: PRM-1's Diabetes ratios (41/67/83%) do not generalise as a Pareto-specific mechanism. PRM is suspended as a Pareto-specific paper candidate. The PRM-1 record stays as the exploratory, training-risk result; it is qualified, not rewritten.

## Descriptive observations (EXPLORATORY — seen after the gate, not tested)
- Pareto filtering behaves like a random subset of the same size (|difference| <= .05 in five of six gate datasets). Selecting the k lowest-risk models (Top-k) gives higher FCR than Pareto in 5/7 datasets at every eps, and ties in the two weak-signal datasets. Top-k never coincided with the Pareto set at eps .05 (only in 1 of 70 dataset-splits, carseats).
- FCR is driven mostly by the size of R relative to the family and by the signal level. In fair and randhie, R(.05) holds 91% and 75% of all subsets on average and almost every Pareto claim is contradicted. At eps .10 every subset of fair and randhie is in R and the Pareto set is the whole path, so no claims remain. The eps .10 median in prm2_gate.json counts those two datasets as -1 and is not meaningful; only eps .05 is a gate quantity.
- At eps .01 the Diabetes Pareto FCR is .217 (PRM-1 training-risk/beta² analogue .41); held-out risk and model reliance roughly halve it.

## Limitations
OLS subset family only; six gate datasets from packaged textbook data; 10 overlapping splits per dataset; the audit half is used both to define R and to compute importance; model reliance evaluates off-support points under correlated predictors; no uncertainty interval at the dataset level.

## Next question (proposed, not run)
HYPOTHESIS PRM-3: summarising the k lowest-risk models (Top-k) produces more contradicted consensus claims than a size-matched random subset of R. This needs a new locked test on data and families not used here (tree ensembles or GAMs, datasets outside the seven above). A Pareto-specific claim is not to be revived on these seven datasets.

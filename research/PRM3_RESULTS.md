# PRM-3 — results of the locked leaderboard-truncation audit (2026-12-07)

Protocol [PRM3_PROTOCOL](PRM3_PROTOCOL.md), committed (73fd478) before results. Code [prm3_leaderboard_audit.py](../experiments/prm3_leaderboard_audit.py), gate [prm3_gate.py](../experiments/prm3_gate.py), raw per-job outputs `experiments/results/prm3/*.json`, merged [prm3_raw.json](../experiments/results/prm3_raw.json), gate summary [prm3_gate.json](../experiments/results/prm3_gate.json). Execution notes: a first serial run hit the 10-minute background limit and wrote nothing; the script was split into dataset x family jobs with no change to computation or seeds. A second parallel attempt was killed for thread oversubscription; the completed run used OMP_NUM_THREADS=1 and OPENBLAS_NUM_THREADS=1. Gate script change before results were read: splits where no Random-k draw made a claim are excluded (undefined FCR, per protocol), not set to zero. Fixture and zero-importance assertions passed.

## Primary gate (eps .05, k 5) — INCONCLUSIVE for both families
Too few eligible datasets: at eps .05 the Rashomon set often holds fewer than 10 models.

F1 (exhaustive subset GLM), 5 eligible datasets (Computers, Diamond and biopsy ineligible):

| dataset | mean R | Top-k FCR | Random-k FCR | D | claims Top/Random | Spearman within Top/Random |
|---|---|---|---|---|---|---|
| Housing | 27.0 | .217 | .105 | +.112 | 46.4/40.5 | .93/.87 |
| Clothing | 43.4 | .371 | .118 | +.253 | 28.2/17.4 | .85/.59 |
| Somerville | 17.0 | .300 | .078 | +.223 | 13.5/10.0 | .75/.62 |
| Hdma | 469.8 | .706 | .459 | +.247 | 56.8/28.8 | .97/.66 |
| Pima.te | 20.2 | .334 | .089 | +.245 | 12.0/8.4 | .80/.59 |

F2 (60-model heterogeneous grid): only Hdma (D +.113) and Pima.te (D +.027) are eligible.

## Secondary settings (pre-declared, not the gate)
| setting | F1 eligible / median D / D>0 | F2 eligible / median D / D>0 |
|---|---|---|
| eps .05, k 10 | 4 / .115 / 100% | 1 / .044 / 100% |
| eps .10, k 5 | 6 / .200 / 100% (passes thresholds) | 6 / .079 / 67% (fails thresholds) |
| eps .10, k 10 | 6 / .195 / 100% (passes thresholds) | 2 / .128 / 100% |

## Reading
- Direction is consistent for subset GLMs on independent data: every eligible F1 dataset in every setting has D > 0. Top-k summaries make more claims, are more homogeneous (higher within-selection Spearman) and are contradicted more often in R. This matches the PRM-2 exploratory observation, but the primary gate is inconclusive, so this is supporting evidence, not a confirmed result.
- Heterogeneous AutoML-like grid: the effect is small or absent where testable (median D .079 at eps .10, k 5; FAILS that setting's thresholds). Under the protocol's decision table, the best-supported reading is "F1 only, nested-subset artefact": nearest-risk subset models differ by one weak predictor and share an ordering.
- The leaderboard-truncation claim for realistic AutoML model zoos is NOT supported by this evidence. A real-leaderboard replication would have to show it, and is not proposed as the next step on this evidence alone.

Decision: PRM-3 not advanced. PRM line (PRM-1 to PRM-3) closed as a manuscript candidate. Retained finding (VERIFIED, scoped): in exhaustive subset-GLM families, consensus among the k lowest-risk subsets is contradicted within the eps-Rashomon set more often than consensus among random k-subsets (11/11 eligible dataset-settings with D > 0 across PRM-3 settings), with lower diversity as the observed correlate. This is not a claim about AutoML leaderboards.

## Limitations
Sampled permutation importance (3 shared permutations); 5 overlapping splits; small textbook tables; F2 is a fixed grid with small Rashomon sets at these tolerances.

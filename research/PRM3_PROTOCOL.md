# PRM-3 — locked protocol: does leaderboard (Top-k) truncation overstate explanation consensus? (2026-12-07)

Status: PROPOSED, locked before any PRM-3 number was computed. Origin: an exploratory observation in [PRM2_RESULTS](PRM2_RESULTS.md), seen after that gate; it is not evidence here and none of the PRM-2 datasets is reused.

## Motivation (documented practice, not novelty)
AutoML Rashomon tooling builds the Rashomon set from a truncated leaderboard (H2O keeps at most 20 models; Woźnica, Rogalska, Sieńko, Cavus, arXiv:2609.36970, preprint) and reports summaries such as the most frequent top-3 features. Those authors note that the empirical set is a subset of the theoretical one but run no representativeness test. Cavus et al. (arXiv:2507.14744) aggregate PDPs over AutoML near-optimal models, and a business-research robustness check uses "the ten highest-performing models" (arXiv:2408.16987). Laberge et al. (JMLR 2023) define consensus partial orders over the whole Rashomon set. Question: relative to the declared threshold Rashomon set R, are consensus claims drawn from the k best models contradicted more often than claims from k models drawn at random from R?

Target: empirical finite candidate families and audit-split loss; not population, causal or universal consensus.

## Hypothesis
H (PRM-3): FCR(Top-k) - FCR(Random-k) > 0, of practically relevant size (>= .10).

## Data (declared before running; pydataset 0.2.0 R tables, NA rows dropped)
Rule: cross-sectional tables with an unambiguous continuous or binary outcome, n >= 300, 7 <= p <= 12 after one-hot encoding (first level dropped). Excluded: panel, time-series, choice, survival, multi-outcome tables; mdvis and DoctorContacts (same RAND HIE source as PRM-2 randhie); Fair (PRM-2 fair).

| id | outcome (loss) | predictors | notes |
|---|---|---|---|
| Computers | price (squared) | 9 | |
| Housing | price (squared) | 11 | |
| Clothing | tsales (squared) | 11 | `sales` dropped as derived from tsales |
| Somerville | visits (squared) | 7 | |
| Diamond | price (squared) | 12 | |
| Hdma | deny (Brier) | 12 | |
| Pima.te | type (Brier) | 7 | |
| biopsy | class (Brier) | 9 | ID dropped |

## Families
- F1 exhaustive subset GLM: OLS (regression) or L2 logistic with C=100 (binary) on all 2^p subsets; standardised inputs.
- F2 AutoML-like heterogeneous grid, 60 models: HistGradientBoosting (learning rate {.05,.1,.2} x max_leaf_nodes {8,16,31} x l2 {0,1}, 200 iterations, no early stopping); RandomForest and ExtraTrees (max_features {.33,.67,1.0} x min_samples_leaf {1,5,20} x seed {0,1}, 100 trees); Ridge alpha {.01,.1,1,10,100,1000} or logistic C {.001,.01,.1,1,10,100}.

## Procedure
- 5 random 50/50 train/audit splits per dataset (seeds 0..4; stratified for binary).
- Loss on audit: MSE on target standardised with train statistics, or Brier score. R(eps) = {audit loss <= (1+eps) min}; eps .05 primary, .10 secondary.
- Importance: permutation loss increase on audit, mean of 3 permutations per feature shared by all models in a split (common random numbers).
- Claims and false claims as in PRM-2 (tau = 1e-10). k = 5 primary, 10 secondary. A split is eligible if |R| >= 2k. Random-k: 200 uniform draws without replacement from R, mean FCR over draws with claims.
- A dataset is eligible for a family if >= 3 eligible splits have >= 1 Top-k claim; D = mean Top-k FCR - mean Random-k FCR over those splits.

## Gate (eps .05, k 5), evaluated per family
Pass: >= 6 eligible datasets, median D >= .10, D > 0 in >= 75% of eligible datasets. Fewer than 6 eligible datasets: INCONCLUSIVE for that family.

Decisions: both families pass, advance "leaderboard truncation overstates consensus" to a real AutoML replication and a remedy comparison. F1 only, treat as a nested-subset artefact. F2 only, advance with a family caveat. Neither, close the PRM line. No change of datasets, eps, k, grids or tau after results; other settings are EXPLORATORY.

## Secondary (descriptive, not gated)
Mean claims per selector, and mean pairwise Spearman correlation of importance vectors within the selection (a diversity proxy for the expected mechanism).

## Evaluator checks
Identical-model fixture gives zero false claims; F1 subsets give exactly zero importance to unused predictors; Top-k contains the risk minimiser.

## Limitations
Sampled permutation importance (shared permutations, 3 repeats); audit half used to define R and importance; small textbook datasets; F2 is a fixed grid, not an AutoML search.

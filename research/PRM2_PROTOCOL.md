# PRM-2 — locked protocol: held-out audit of Pareto-induced false consensus (2026-12-07)

Status: PROPOSED and locked before any PRM-2 result was computed. Follows PRM-1 ([THEORY](THEORY.md)), which was descriptive, used three overlapping Diabetes splits, training risk and no matched controls.

## Question
When an analyst reports a feature-importance ordering "agreed by all selected near-optimal models", how often is that ordering contradicted inside the declared Rashomon set? Is Pareto (accuracy x sparsity) filtering worse than matched non-Pareto selections of the same size, or is the effect a generic consequence of summarising a small subset?

Target: empirical, finite candidate family; not population or causal importance, not universal consensus.

## Data (fixed rule, declared before running)
Every regression table shipped inside an installed package (sklearn, ISLP, statsmodels) checked on 2026-12-07 with 7 <= p <= 12 predictors after one-hot encoding (first level dropped), no missing values after dropping rows with NA, n >= 300. Network sources (PMLB/OpenML) were unreachable in this environment (HTTP 403); this is an access constraint, not a selection on results.

| id | source | target | predictors | role |
|---|---|---|---|---|
| diabetes | sklearn | disease progression | 10 | NOT independent (PRM-1 used it); reported, excluded from gate |
| boston | ISLP | medv | 12 (chas binary) | gate |
| auto | ISLP | mpg | 6 numeric + origin dummies (8) | gate |
| carseats | ISLP | Sales | 7 numeric + ShelveLoc(2) + Urban + US (11) | gate |
| credit | ISLP | Balance | 6 numeric + Gender, Student, Married, Ethnicity(2) (11); ID dropped | gate |
| fair | statsmodels | affairs | 8 | gate |
| randhie | statsmodels | mdvis | 9 | gate |

Excluded by the rule: Hitters (19), College (17), small statsmodels tables (n<300).

## Procedure
- 10 random 50/50 train/audit splits per dataset (seeds 0..9). Splits overlap across repetitions; the dataset is the unit of the gate.
- Standardise predictors and target with train statistics. Candidate family: OLS with intercept on all 2^p predictor subsets, fit on train only.
- Risk: audit MSE. Rashomon set R(eps) = {audit MSE <= (1+eps) min audit MSE}, eps in {.01, .05, .10}; eps=.05 primary.
- Importance: exact all-pairs model reliance on audit (Fisher et al. e_switch minus e_orig), averaged over all n(n-1) ordered row swaps, closed form for linear models; unused predictors have importance 0.
- Claim on selection F: ordered pair (i,j) with min_{f in F}(I_i-I_j) > tau. False claim: some f in R has I_i-I_j < -tau. tau = 1e-10. FCR(F) = false/claims (undefined when no claims; counted separately).
- Selectors F subset R:
  1. Pareto: models in R not dominated in (audit MSE, cardinality).
  2. Top-k: the |Pareto| lowest audit-MSE models in R.
  3. Random-k: |Pareto| models drawn uniformly without replacement from R, 200 draws, mean FCR over draws with claims.

## Gate (eps=.05, six gate datasets; per-dataset value = mean over splits with >=1 Pareto claim)
- G1 prevalence: median Pareto FCR >= .25 AND >= 4/6 datasets have a false Pareto claim in >= 5/10 splits.
- G2 Pareto-specificity: Pareto FCR - Random-k FCR >= .10 in >= 4/6 datasets AND Pareto FCR - Top-k FCR >= .10 in >= 4/6 datasets.

Decisions: G1 and G2 pass, the Pareto-specific mechanism advances to a cross-family test. G1 passes and G2 fails, the effect is reframed as generic small-subset consensus; Pareto is not special. G1 fails, PRM-1 does not generalise and PRM is suspended. No retuning of eps, tau, split ratio, dataset list or selectors after seeing results; any later variation is EXPLORATORY.

## Evaluator checks (before reading gate numbers)
Closed-form model reliance against brute-force enumeration of all swaps on small n; zero importance for unused predictors; Pareto set is nonempty and contains the audit-risk minimiser.

## Known limitations
OLS subsets only (no trees/ensembles); audit half used both to define R and to compute importance (standard validation-Rashomon practice, no third split); model reliance under correlated predictors evaluates off-support points.

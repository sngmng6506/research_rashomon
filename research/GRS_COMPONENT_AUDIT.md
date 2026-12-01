# Public GRS component audit v3.7 — 2026-12-01

## Provenance and scope
Found author repository https://github.com/Sichao-Li/generalized_rashomon_set and PyPI https://pypi.org/project/generalized-rashomon-set/0.2.0/ (released 2026-10-20). PyPI provenance identifies commit 27eda13183e44a5cc0179c887746c47c934b14a8. Inspected pinned _search.py, _feature_space.py, _attribution.py and _explainer.py. This supersedes v3.6's failure to locate author code. Version 0.2.0 describes greedy single-mask sampling; it is not established that this refactored package exactly reproduces all AISTATS 2026 experiments or Eq. 12–14 subgradient implementation. Its interaction stage also uses multi-feature masks; this audit concerns single-mask sampled_models() stage ONLY, not interaction stage or arbitrary joint masks. Original code is MIT licensed. No upstream modifications or issues posted.

Package install/download failed in container (no matching distribution from available pip index; direct wheel download failed). Retrieved _search.py via GitHub and transferred verbatim into local runtime; git hash-object verified blob 12e61f0b83cb7666f33b5bfaf88af590c1a51d62. Executed actual upstream greedy_mask_search (4 feature/direction traces per case) with minimal adapters matching TabularFeatureSpace.apply_mask and model_loss; no full RashomonExplainer, dependency installation, permutation RNG or package CI. Exact independent-donor PFI evaluated separately by all 8x8 observation/donor pairs, not upstream Monte Carlo estimator. All 88 returned rows (including duplicates) checked against boundary-specific risk caps and direct MSE. Two constructed eight-atom uniform populations have exact means/covariances and independent Rademacher noise. No fitted data or inference experiment.

Reproduction:
```sh
git clone https://github.com/Sichao-Li/generalized_rashomon_set.git
git -C generalized_rashomon_set checkout 27eda13183e44a5cc0179c887746c47c934b14a8
python experiments/grs_component_audit.py generalized_rashomon_set/src/generalized_rashomon_set/_search.py
```
Requires numpy; script checks upstream Git blob identity before executing. Original upstream file not vendored.

## I5 [DERIVED baseline] Two different undercoverage mechanisms
For centered two-feature linear squared risk, covariance S positive definite, Bayes coefficient b, c=S b. Independent marginal singleton PFI difference is 2(c1 beta1-c2 beta2); quadratic cross terms cancel. With v=(c1,-c2), minimum over ellipsoid (beta-b)^T S(beta-b)<=eps equals 2(v^T b-sqrt(eps v^T S^-1 v)); attained at b-sqrt(eps) S^-1 v/sqrt(v^T S^-1 v) for v!=0. Classical ellipsoid optimization. This query-directed coefficient perturbation is a known analytic baseline, not a general black-box sampler.
- Correlated zero-support reference (rho=.99, b=(1,0), eps=.04): original function marks unused feature insensitive and cannot introduce its coefficient. All masked single models agree; full space reverses (I4).
- Independent dense reference (S=I, b=(sqrt(.55),sqrt(.45)), eps=(.1/.85)^2): no ill-conditioning, no zero reference coefficient. Any unrestricted joint multiplicative mask can represent any linear beta. But single-mask union only moves along individual axes. All such feasible models have contrast >=2(.1-sqrt(eps)*sqrt(.55))>0; full minimum 2(.1-sqrt(eps))<0. This is the I2 joint-versus-marginal obstruction, now exercised against an actual public search component. The exact joint mask (15/17,19/17) attains the full minimum at risk boundary. No algorithm speed comparison. No claim that the complete package or original paper never generates joint masks.

## Verified outputs
Local Python/NumPy 2.3.5, actual SHA-verified search component. See experiments/results/grs_component_v37.json (recorded output) and experiments/grs_component_audit.py.
|case|epsilon|rows|sample minimum I1-I2|full minimum I1-I2|sample first-order FER|
|---|---:|---:|---:|---:|---:|
|correlated_zero|.04|44|1.600000|-3.628570|.800000|
|independent_dense|.01384083045|44|.025540|-.035294|.664460|
Independent dense exact full FER =4 sqrt(eps)(sqrt(.55)+sqrt(.45)) = about .66468; each sampled coordinate width within .002 of exact. Thus near-perfect marginal coverage and missed reversal occur in actual single-mask search, not just hypothetical sample choice. Rank reversal is a population target, not a defect in the implementation's advertised sampling target. Full matrix PFI of these single masks calculated by the audit, not package output.

## Prior art and decision
Fisher et al. MCR (https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/) and Laberge et al. Partial Order in Chaos (https://www.jmlr.org/papers/volume24/23-0149/23-0149.pdf#page=18; indexed excerpt on trust-region subproblem) already optimize explanations over linear/additive risk ellipsoids. AISTATS 2026 publisher abstract https://proceedings.mlr.press/v300/li26a.html emphasizes attribution-diverse sampling, not certified universal rank agreement. No PDF proof audit completed in this turn. The actual component reproduces known I2/I4 gaps, useful for benchmarking representation and search errors separately. Not a bug report, a full implementation replication, a new optimization method or sufficient novelty. Retain all earlier negative gates. Next gate: if pursuing practical coverage, run full pinned package on a real or synthetic benchmark with independently certified joint targets and compare direct optimization/multi-mask baseline; first confirm that those targets are within its documented scope. No flagship reopened, no conference readiness.

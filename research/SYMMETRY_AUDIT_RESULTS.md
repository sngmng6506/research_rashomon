# Symmetry audit v2.8 — diagnostic, not a new flagship
2026-12-01. Locked protocol commit ff480fe612519fd83a13cdfd60d063b338ab6393 before running. Executed underlying JS function, seed 20261202, 1800 independent training samples (3 laws x 3 n x 200), 14400 selected/refitted outputs (4 methods x 2 arms). Same data for raw and shuffled arms. Full counts: experiments/results/symmetry_audit_v28.json. No independent Node checkout or CI.

## Results [VERIFIED]
Exact support collision estimates use distinct training runs; raw/shuffled not independent within a draw. Population MSE evaluates fitted coefficients analytically, not training error. All groups balanced in all observed runs. Orbit agreement therefore 1 (group counts), which is not individual feature identification.
|Law|n|Method|Raw collision|Shuffled collision|Raw MSE|Shuffled MSE|Raw distinguished rate|Shuffled distinguished rate|
|---|---:|---|---:|---:|---:|---:|---:|---:|
|symmetric|64|best_subset|0.0647|0.0647|0.4506|0.4506|0.065|0.065|
|symmetric|64|forward|0.0632|0.0632|0.4490|0.4490|0.065|0.065|
|symmetric|64|tolerance_first|0.0678|0.0619|0.4501|0.4495|0.035|0.070|
|symmetric|64|fixed_first|1.0000|0.0601|0.4488|0.4495|0.000|0.055|
|symmetric|512|best_subset|0.0671|0.0671|0.4351|0.4351|0.020|0.020|
|symmetric|512|forward|0.0649|0.0649|0.4351|0.4351|0.020|0.020|
|symmetric|512|tolerance_first|0.1044|0.0648|0.4351|0.4352|0.000|0.035|
|symmetric|512|fixed_first|1.0000|0.0646|0.4351|0.4351|0.000|0.090|
|symmetric|4096|best_subset|0.0643|0.0643|0.4335|0.4335|0.065|0.065|
|symmetric|4096|forward|0.0623|0.0623|0.4336|0.4336|0.065|0.065|
|symmetric|4096|tolerance_first|0.5931|0.0621|0.4336|0.4335|0.000|0.060|
|symmetric|4096|fixed_first|1.0000|0.0643|0.4335|0.4335|0.000|0.070|
|weak|64|best_subset|0.0693|0.0693|0.4266|0.4266|0.140|0.140|
|weak|64|forward|0.0654|0.0654|0.4288|0.4288|0.085|0.085|
|weak|64|tolerance_first|0.0648|0.0714|0.4312|0.4256|0.085|0.145|
|weak|64|fixed_first|1.0000|0.0627|0.4493|0.4374|0.000|0.020|
|weak|512|best_subset|0.2951|0.2951|0.3938|0.3938|0.520|0.520|
|weak|512|forward|0.1640|0.1640|0.4012|0.4012|0.355|0.355|
|weak|512|tolerance_first|0.0886|0.1625|0.4108|0.4016|0.135|0.350|
|weak|512|fixed_first|1.0000|0.0622|0.4351|0.4201|0.000|0.080|
|weak|4096|best_subset|1.0000|1.0000|0.3760|0.3760|1.000|1.000|
|weak|4096|forward|0.8378|0.8378|0.3785|0.3785|0.915|0.915|
|weak|4096|tolerance_first|0.2420|0.3993|0.3929|0.3873|0.420|0.610|
|weak|4096|fixed_first|1.0000|0.0618|0.4336|0.4200|0.000|0.050|
|strong|64|best_subset|1.0000|1.0000|0.1440|0.1440|1.000|1.000|
|strong|64|forward|0.6012|0.6012|0.1814|0.1814|0.770|0.770|
|strong|64|tolerance_first|0.9900|1.0000|0.1447|0.1440|0.995|1.000|
|strong|64|fixed_first|1.0000|0.0633|0.4502|0.3748|0.000|0.050|
|strong|512|best_subset|1.0000|1.0000|0.1399|0.1399|1.000|1.000|
|strong|512|forward|1.0000|1.0000|0.1399|0.1399|1.000|1.000|
|strong|512|tolerance_first|1.0000|1.0000|0.1399|0.1399|1.000|1.000|
|strong|512|fixed_first|1.0000|0.0653|0.4351|0.3636|0.000|0.075|
|strong|4096|best_subset|1.0000|1.0000|0.1393|0.1393|1.000|1.000|
|strong|4096|forward|1.0000|1.0000|0.1393|0.1393|1.000|1.000|
|strong|4096|tolerance_first|1.0000|1.0000|0.1393|0.1393|1.000|1.000|
|strong|4096|fixed_first|1.0000|0.0612|0.4335|0.3666|0.000|0.060|

BSS and forward selected identical support under both orders on all 1800 paired draws each (5400 checks including BSS score equality). No order dependence observed in these continuously distributed designs; this does not establish universal invariance of greedy implementations. Under exact symmetry, collision near 1/16 (one selected per group), while tolerance-first reaches .5931 raw vs .0621 shuffled at n=4096, with fitted MSE .4336 vs .4335. Fixed-first is an intentional positive control, not a competitive learning method. Under weak distinction at n=4096, BSS chooses both distinguished features in 200/200 runs and has collision 1 in both arms. Tolerance-first raw collision .2420 vs shuffled .3993, and raw MSE .3929 vs .3873: when symmetry is broken, the raw-shuffled gap can be negative and is NOT the E3 label-concentration identity. Under strong distinction BSS and forward at n>=512 select distinguished pair in all observed runs. Fixed-first has raw collision 1 even when substantially worse than optimum. No uncertainty interval for these finite simulation estimates, no empirical claim about LASSO, Sparse GAM, real data, causality, or unknown exchangeability.

## E5 [DERIVED; elementary finite-support limit]
For exact symmetry in this DGP all 16 balanced pairs have the same population optimum L*=.1+2*.2/1.2=.433333..., whereas same-group pairs have risk .1+1+.2/(2+.2)=1.190909... . With fixed tolerance .02, empirical OLS support minima converge almost surely simultaneously over the 28 supports (strong law, SPD inverse continuity). Consequently eventually every balanced pair and no same-group pair lies within the tolerance of the empirical optimum. Tolerance-first converges almost surely to the lexicographically first balanced pair in input order; raw collision tends to 1, shuffled collision tends to 1/16 by independent uniform within-group permutations and bounded convergence, while both fitted population risks converge to L* almost surely (finite supports and coefficient convergence). Thus more data can amplify arbitrary position preference in this specific near-optimal selector. This is a designed positive-control phenomenon, not a theorem about standard best subset, LASSO or general stability selection. Existing E3 identity explains it.

## Prior art (retrieved in this turn)
- Meinshausen and Buehlmann, Stability selection, JRSS B 2010: https://onlinelibrary.wiley.com/doi/10.1111/j.1467-9868.2010.00740.x/full . Search excerpt explicitly mentions order-independent selection under exchangeable feature distributions.
- Stability selection via variable decorrelation, Statistics and Computing 2026: https://link.springer.com/article/10.1007/s11222-026-10916-7 . Search excerpt explicitly highlights variable ordering dependence and discusses unequal selection frequencies of equally relevant correlated variables. Strong overlap with generic order-sensitivity motivation; no priority claim.
- Nogueira et al., JMLR 2018: https://www.jmlr.org/beta/papers/v18/17-514.html . Existing chance-corrected stability and statistical inference. For fixed k our pairwise corrected overlap equals the usual population variance-based stability.
- A Stability Measure for Correlated Features (ECML PKDD 2019): https://ecmlpkdd-storage.s3.eu-central-1.amazonaws.com/former-websites/2019/downloads/paper/211.pdf . Search excerpt confirms correlated-feature stability measure literature. 
- An Importance Weighted Feature Selection Stability Measure, JMLR 2021: https://jmlr2020.csail.mit.edu/papers/v22/20-366.html . Abstract/excerpt explicitly addresses highly correlated groups.
Search excerpts only, not proof-level audit; no new metric claimed.

## Gate [REJECTED standalone flagship]
Prespecified standard-selector collision gap >=.10 not observed (all exactly zero in paired runs). The conspicuous failure arises in deliberately label-sensitive controls; no newly established scientifically meaningful failure beyond known exchangeability/order effects. Suspend symmetry audit as standalone top-conference direction. Retain E1–E5 and code as diagnostics for future stable sparse GAM studies. Do not tune thresholds to reopen the gate. Earlier certification and transition branches remain suspended. Next: consolidate retained results by research question, not chronology, and evaluate a distinct question with a proof-level prior-art comparison BEFORE deriving additional routine variants. No venue readiness.

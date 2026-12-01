# v2.5 falsification — negative practical result
Protocol locked at 3a0fd590d8a674b0831a26fb01ea12539e7b00dd before simulation. Source: experiments/falsification.mjs; full counts and population truth: experiments/results/falsification_v25.json. Executed underlying JS function in tool runtime, seed 20261201 (32-bit LCG); not an independent Node checkout. Finite categorical counts represent iid draws in the simulation model, subject to the ordinary limitations of a pseudo-random generator. All 16 design cells retained, 100 replications each. Training and evaluation each have the listed n; total sample size 2n. Pairwise verdicts at fixed and truth-relative tolerances, not joint-order SOCPs. Oracle is a diagnostic, not a feasible method.
 
## Results [VERIFIED]
Correct decisive verdict yield (%), denominator includes all queries including true ties; no wrong verdict observed.
|Law|n|B31|B38|B40|Oracle B31|Mean maximum nuisance radius|
|---|---:|---:|---:|---:|---:|---:|
|independent|512|0.00|0.00|0.00|0.00|0.597|
|independent|4096|0.85|0.00|0.00|5.90|0.193|
|independent|32768|16.65|11.63|12.44|28.77|0.066|
|independent|131072|37.50|16.67|16.67|50.60|0.033|
|ising|512|0.00|0.00|0.00|0.00|1.653|
|ising|4096|0.00|0.00|0.00|0.29|0.519|
|ising|32768|6.83|0.00|0.00|15.85|0.178|
|ising|131072|12.50|10.42|10.42|45.50|0.088|
|rare|512|0.00|0.00|0.00|0.00|1.990|
|rare|4096|0.00|0.00|0.00|0.00|1.713|
|rare|32768|0.00|0.00|0.00|8.33|0.503|
|rare|131072|0.00|0.00|0.00|30.00|0.241|
|interaction|512|0.00|0.00|0.00|0.00|0.597|
|interaction|4096|0.00|0.00|0.00|0.00|0.193|
|interaction|32768|13.94|0.00|0.00|36.92|0.066|
|interaction|131072|44.33|8.33|21.47|63.89|0.033|

All methods: observed familywise wrong and rectangle-miss counts zero in every 100-replicate cell. No nominal coverage validation: high abstention and finite Monte Carlo resolution. Aggregate across heterogeneous scenarios is descriptive only:
- B31: 5666/72000 correct decisions; 0 wrong; 66334 abstained; 0/16800 correct at .9/1.1 times threshold; 1562/37600 true-conflict queries correctly certified.
- B38: 2158/72000 correct decisions; 0 wrong; 69842 abstained; 0/16800 correct at .9/1.1 times threshold; 0/37600 true-conflict queries correctly certified.
- B40: 2670/72000 correct decisions; 0 wrong; 69330 abstained; 0/16800 correct at .9/1.1 times threshold; 400/37600 true-conflict queries correctly certified.
- oracle_B31: 12521/72000 correct decisions; 0 wrong; 59479 abstained; 0/16800 correct at .9/1.1 times threshold; 5688/37600 true-conflict queries correctly certified.
No observed nuisance-radius failure (0/1600). All methods have zero near-threshold yield including oracle, even at maximum n. Do not infer intrinsic impossibility: the inequalities are conservative. Evaluation time reported in JSON uses coarse wall-clock milliseconds on aggregated counts; many readings zero, no meaningful runtime ranking or end-to-end speedup claim. No direct comparison with external MCR implementations or recent preprint; different targets prevent naive comparison. No real-data or full CI. 

## Locked gate [REJECTED practical flagship]
At each n<=32768, the number of laws meeting 20% B40 correct yield is zero, and the number meeting +5pp vs B38 is zero. Gate fails; do not change cutoff or exclude hard laws. B40 reduces norm radii (e.g. independent at n=32768: .424 to .311), but that improvement does not deliver decisions. B31 is stronger than B40 for this pairwise task across tested nonzero-yield cells (at least as good; B40 has broader query scope). At n=131072, B31 reaches 37.50% independent and 44.33% interaction, yet rare remains zero. Oracle B31 also has no near-threshold decisions: nuisance uncertainty is NOT the only bottleneck. Max-cell radii dominate in rare case; e.g. .503 at n=32768 and .241 at 131072. The conservative center/norm bounds additionally limit power even with oracle regressions. This is evidence against practical flagship status of this implementation, not against the exact population identities or all possible inference procedures.

## Decision
Suspend B40 practical flagship and broader full-reference certification as a TOP-conference submission candidate on current evidence. Retain B26–B41 as mathematically scoped results. Do not immediately retune experiment or extend more classical bounds. If revisiting, pre-specify a separate targeted study of probability-weighted nuisance radii and sharper joint margin scores, with a new held-out seed/design and a target-matched strong inference comparator; require a concrete argument for improved power before implementation. A positive result would still need proof-level novelty audit. Otherwise consolidate compactly and select a distinct research question. No conference readiness.

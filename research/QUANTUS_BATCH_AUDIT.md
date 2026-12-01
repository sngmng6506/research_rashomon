# Quantus Sensitivity-N batch audit (2026-12-01)
[VERIFIED component defect; scope limited] Pinned upstream commit 9d2027dba7913b6cdcf023af17eff6309ff290c9. No manuscript candidate activated.

## Question and expected invariant
For the current cross-sample correlation interpretation (not the original paper's metric), with fixed prediction-delta and attribution records, partition into batches and permutation of samples should not alter pooled correlation. This invariant follows from the definition of pooled Pearson correlation. Counterexample sought using identical four rows, with batch size or ordering changed, independent pooled reference, and singleton boundary. Exploratory bug audit, not preregistered confirmation or representative benchmark.

## Source evidence
- https://github.com/understandable-machine-intelligence-lab/Quantus/blob/9d2027dba7913b6cdcf023af17eff6309ff290c9/quantus/metrics/faithfulness/sensitivity_n.py (blob 363645d0c1799287705f0c64563467bd8a0e949e): evaluate_batch returns one dictionary per batch; custom_postprocess reads only evaluation_scores[0].
- https://github.com/understandable-machine-intelligence-lab/Quantus/blob/9d2027dba7913b6cdcf023af17eff6309ff290c9/quantus/metrics/base.py (blob 521592ce2e06ed3b6a441f2fdcd5bf8e1ec2c0ec): loops through batches, extends scores, then postprocesses.
- https://github.com/understandable-machine-intelligence-lab/Quantus/blob/9d2027dba7913b6cdcf023af17eff6309ff290c9/quantus/functions/similarity_func.py (blob e408818c523107047cfd60c79cb7f3bd4e4a6e5a): batched Pearson over rows.
- https://github.com/understandable-machine-intelligence-lab/Quantus/issues/354 : original September/October 2024 discussion already reports wrong correlation axis, top-n instead of random subsets, singleton failure. November 22 2026 comment also reports noncumulative attribution sum and linear fixture. Do not claim these as novel. Reviewed issue text does not explicitly identify first-batch truncation, but no exhaustive issue/PR/history search or priority claim.

## [VERIFIED QBA-1] First-batch truncation
Executed experiments/quantus_batch_audit.py with Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0. Container network DNS failed; extracted source methods manually from connector output, matched FNV-1a text checksums to fetched pinned methods (66e17623 and 904a62ca), compiled and executed actual function excerpts with synthetic records and a simple namespace; emulated base loop's extend, not complete model wrapper or installed Quantus. Checksums are noncryptographic integrity checks; complete upstream files not downloaded locally. Synthetic pred_deltas rows [(1,2,3),(2,4,6),(1,2,3),(2,4,6)], att_sums rows [(1,2,3),(2,4,6),(2,4,6),(1,2,3)]. Observed exact results:
- batch=2, order 0,1,2,3: [1,1,1]
- batch=2, order 2,3,0,1: [-1,-1,-1]
- batch=4, either order: [0,0,0]
- independent pooled np.corrcoef: [0,0,0]
- batch=1: ValueError: x and y must have length at least 2.
All assertions passed. No trained model, actual input perturbations, installed metric invocation, published result replication or CI. No claim that synthetic records represent every attribution method. Reproduction: checkout pinned upstream revision, run python experiments/quantus_batch_audit.py /path/to/Quantus/quantus/metrics/faithfulness/sensitivity_n.py /path/to/Quantus/quantus/functions/similarity_func.py . Local execution used extracted excerpts as noted. Script is stored without upstream source duplication.

## Decision
First-batch-only aggregation is a concrete defect for this metric implementation. Concatenating records before computing correlations is a plausible repair of truncation only, not a fix for subset sampling, stepwise sums or original Sensitivity-N semantics. Pooled cross-sample correlation is a comparator for batching invariance, not a paper-faithful Sensitivity-N score. No upstream changes submitted. Do not infer prevalence or invalid published results. Gate for research: demonstrate real benchmark impact on a pinned full installation, distinguish known protocol mismatch and separate defects, establish whether failure extends to an independently motivated general evaluation issue. Otherwise software bug report, not top-conference contribution. Existing v5.0–v5.6 negative gates remain binding.

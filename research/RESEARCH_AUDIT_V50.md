# Research audit v5.0 — 2026-12-01

Pinned starting main: 4f3b3e907f368e775b504ac2fc8af8838b308569. Audit, not a new theorem or experiment protocol. All previous negative gates remain binding.

## Reproducibility [VERIFIED]
Retrieved and re-executed the twelve standalone JavaScript run functions from GitHub in the JS tool runtime, compared parsed output against corresponding stored JSON. All matched exactly as JSON-serialized values, except v2.5's meanEvaluationMs fields intentionally excluded (wall-clock measurements). This is a replay of the existing code, not independent algorithmic replication.
- falsification.mjs / falsification_v25.json: PASS
- symmetry_audit.mjs / symmetry_audit_v28.json: PASS
- metric_inversion.mjs / metric_inversion_v34.json: PASS
- sampling_adequacy.mjs / sampling_adequacy_v35.json: PASS
- mask_family_audit.mjs / mask_family_v36.json: PASS
- nonlinear_mask_fis.mjs / nonlinear_mask_fis_v39.json: PASS
- frozen_output_adapter.mjs / frozen_output_adapter_v40.json: PASS
- completeness_oracle_audit.mjs / completeness_oracle_v41.json: PASS
- direction_selection.mjs / direction_selection_v46.json: PASS
- unknown_design_detection.mjs / unknown_design_detection_v47.json: PASS
- summary_identification.mjs / summary_identification_v48.json: PASS
- joint_summary_identification.mjs / joint_summary_identification_v49.json: PASS

Local Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, sklearn 1.8.0: verified Git blob hashes of local v4.2/v4.3 source against GitHub (59c3c623681cb86a9981970fa02d068cd712cdb1, e04e23dc0f5c4a68451197375e7983778597d735). Re-executed both scripts. v4.2 full JSON SHA256 231f8b244743c1619f5f7033350a07f651a3ccedffb8b90adc429ba58843e8f5 matches prior local output and documented hash; regenerated compact verdict CSV Git blob 11f62c8b7f4d5f4f930aadc2ae5ed9b991e287c9 matches repository. v4.3 output SHA256 e0bdf5972b75c075ed23094bc30b28d222c92cd8d45bb3b78ba3321fc5e23532 matches prior local output byte-for-byte. Repository v4.3 JSON has different key ordering (df_gap placed last); visual numerical comparison agrees; no claim of byte identity with repository. Local v4.4/v4.5 Python sources also match GitHub blobs but not rerun this turn.
Repository git ls-remote failed DNS. No full checkout, CI, or exhaustive replay of older scripts, upstream GRS components or all Python programs. Added experiments/replay_saved_results.mjs for future local checkout: child-process execution, exact integer/discrete comparison, floating tolerance, skip only v2.5 timing fields. Runner itself not executed against a full checkout here; underlying twelve scripts were actually replayed. No external source retrieval in this audit; prior-art claims are inherited from earlier records, not freshly verified.

## Mathematical scope audit
Re-read B1–B4, B19–B22, K1–K6. No contradiction found in this limited review; not a certification of every proof.
- B1–B4: fixed squared population loss and closed linear function spaces; common absolute risk budget needed for nesting at unequal optimal risks. Conditional difference-PFI linearity relies on distribution-preserving conditional replacement, not arbitrary marginal replacement. Exact joint range preservation requires the relevant representers and common center.
- B19–B22: original additive means require at most d conditional-mean directions; recursive uniform closure can require maximal proper interaction order and quadratic dimension on the Ising path. Do not confuse these targets or imply an exponential known-law dimension lower bound.
- K1–K3: sharp pairwise interval with exact risk summaries; oracle paired predictions, not fitted regressions. K4–K6: grouped Gaussian construction explicitly allows shared W; only closure attainment asserted at singular boundaries. Coordinate moment query counts are not communication bits or sample complexity.
- I8–I11: diagnostics concern fixed zero-noise multiplicative mask families and convex output ensembles; no general neural-network result or evidence of original GRS implementation failure outside intended target.
- No proof-level novelty exclusion completed. Prior fixed-class ellipsoid optimization, conditional regression, moment geometry and classical hypothesis testing overlap remains substantial.

## Gates [REJECTED; reproduced]
v2.5: correct decisive query counts B31=5666, B38=2158, B40=2670, oracle B31=12521 out of 72000 each. Locked B40 gate remains false (zero qualifying laws at n<=32768).
v2.8: 14400 refitted outputs, 5400 invariance checks, gate false; deliberate label-sensitive controls do not demonstrate standard-selector failure.
v4.2: actual-data empirical gate false. No rescue by post-hoc v4.3 bias correction or v4.4–v4.6 changes of target/assumptions.

## Consolidated disposition
Retain B1–B25 as most coherent theory baseline, B26–B41 and K1–K6 as oracle/identification results; retain H/I as diagnostic tests, not manuscripts. Transport, symmetry, transition, loss semantics, allocation and all practical certification candidates remain suspended. No candidate demonstrates an unmet practical requirement, proof-level novelty AND independent target-matched validation together. No conference readiness. Stop routine expansions or repeated no-progress commits. Resume only on an independently motivated external application or a concrete proof/implementation defect; use a new locked protocol and strong existing baseline. The user's goal of top-tier research is not achieved by accumulating more lemmas or replay counts.

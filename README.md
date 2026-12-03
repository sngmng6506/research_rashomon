# Rashomon Effect Research

## Objective
Understand what can and cannot be inferred about explanations from near-optimal predictive models, and what information can resolve ambiguity. Target NeurIPS / ICML / ICLR; venue readiness and novelty are not established.

Theory first; predictive performance is a control or validation, not the primary contribution. Start with linear models, then additive models and broader hypothesis classes only when justified. Prior work on stable sparse GAM feature selection motivates, but does not restrict, the question.

## Current research decision (2026-12-02)

**SUSPENDED — no active manuscript.** After the user's request to resume, [ensemble joint-law identification](research/SAMPLING_ADEQUACY.md) is a distinct candidate: four-atom parity ensembles match every three-point predictive law and explanation mean/variance at identical member risk, yet their strict rank consensus differs. Exact reversal probability is partially identified on [0,1/8]; 46 integer enumeration checks passed. Classical coupling obstruction; novelty not established. [CatBoost summary-interface audit](research/SAMPLING_ADEQUACY.md) executed on real diabetes data: mean PFI is recoverable from summary moments, but a finite-query arbitrary-function completion matching all summaries and original member test predictions has a negative BMI–BP contrast despite actual 8/8 agreement. Both CatBoost output modes exist, so no demonstrated deployment access constraint or second CatBoost ensemble. [Linear structural diagnostic](research/SAMPLING_ADEQUACY.md): two four-member linear ensembles have identical all-input prediction means/covariance and identical member risk .09, but minimum conditional-PFI contrasts +.12 and -.048 (37 checks). However a single full predictive distribution at the known contrast direction recovers its law exactly, and full-rank member-level design predictions identify the coefficients. Classical rotation/projection geometry; next requires a documented summary-only decision need beyond direct access and classical moment bounds. No new trained ensemble or proof-level novelty. Previous branches and negative gates remain suspended. The retained earlier question is whether a predictively adequate class preserves the explanation claims of a declared richer reference class under a shared risk cap. B1–B25 are the primary theoretical baseline, not a novelty claim or a validated procedure. See [research selection](research/RESEARCH_SELECTION.md) and [class dependence](research/CLASS_DEPENDENCE.md).

| Evidence | Disposition |
|---|---|
| B1–B25, population squared loss and conditional difference-PFI | Retain scoped proofs, counterexamples and finite-population oracle. |
| v2.5 / v2.8 / v4.2 | Locked empirical gates rejected; no posthoc rescue. See [audit](research/RESEARCH_AUDIT_V50.md). |
| Common-cap Wisconsin pilot | No eligible nonlogistic model at either fixed cap; comparison infeasible, not evidence of consensus. |
| Log-loss F6/F6-T | Exact all-budget obstruction, but no meaningful practical approximation failure demonstrated. |
| External application and utility screens | No documented unmet requirement with matched data and strong comparator failure. |
| Quantus / CASHomon | Scoped implementation diagnostics; original published-result impact unverified. |

[Typed verdicts diagnostic (TV1–TV5)](research/CLASS_DEPENDENCE.md): upstream function-level rare-event failure reproduced (37/100 errors in fixed rare-event exclusion fixture); classical finite-sample alternatives trade power for coverage, and a two-point information bound limits safe structural certification. [Executable replay](experiments/typedvi_replay.py) verifies pinned source sections and all twelve reported count triples. TV5 found an inference-versus-total-sample budgeting discrepancy; the 27 archived real-data runs have positive aggregate loss critical values, but individual loss widths and original-result impact are unknown. Full upstream package integration and real-world prevalence unverified; diagnostic only, not an active manuscript.

[Unsupervised relationship consensus (DR1–DR4)](research/RESEARCH_SELECTION.md): calibration-boundary and near-optimal geometric witnesses distinguish marginal agreement, joint realizability and utility. The implementation's robust distance score differs from expected neighbor overlap; direct frequency selection is optimal for the unconstrained overlap target. A representative eligible graph guarantees at least C² overlap when the unconstrained optimum is C, limiting the absolute gain to C(1−C). Classical baselines, no original-data replication; candidate closed.

[Decision-relevance screen](research/EXPLANATION_UTILITY_V56.md): Guo et al. (ICML 2026) already frame explanation value through decisions, and generic action-utility equality follows classical value of information. No independently specified constrained decision, measured utility or matched baseline failure; the broad candidate is rejected. The next input must be a concrete unmet requirement or substantive open claim, not another generic disagreement metric.

[Cell-fate aggregation (CF1–CF4)](research/RESEARCH_SELECTION.md): actual supplied CoSpar H5AD audited (49,116 cells, 5,857 observed clones); [reproducible inventory](experiments/lineage_h5ad_audit.py) and [aggregate results](experiments/results/lineage_h5ad_cf4.json). Exploratory undiff-day2 to named-day6 cohort contains 978 clones, of which 234 have mixed late states and 37 tied modes. Input transfer blocker resolved for independent analysis; biological mapping, clone-separated evaluation and strong comparator failure remain unverified. Corrected CF1 matrices absent. No new model training or manuscript activation.

**Resume gate:** a new research increment requires (1) an independently specified decision or substantive open claim, (2) accessible evidence with a declared loss, explanation target and common risk budget, (3) a documented limitation of the nearest strong existing method, and (4) a falsifiable test with independent evaluation. A concrete verified defect may be investigated separately without treating it as a paper candidate. The absence of a new input is a stop condition, not a reason for another routine literature sweep, synthetic variant, retuning or status-only commit. Do not promote mathematical possibility to empirical prevalence or venue readiness.

The detailed historical records below remain intact. This section supersedes historical uses of “Current” and “Active” elsewhere; [NORTH_STAR](research/NORTH_STAR.md) is the enduring question, not a second live status.

## Parallel candidate — suspended after P5 (2026-12-01)

[Partial rationale and preference augmentation](research/PREFERENCE_AUGMENTATION.md): externally motivated by Peng et al. ICML 2024, with pinned FlightPref data from Lin et al. ACL 2022. Truthful strongest-feature feedback need not imply invariance to omitted-feature swaps; a noiseless worst-pair comparison using local group-contribution signs can certify all swaps under additive rewards. Exact arithmetic and exploratory data audit: 225/1035 oracle top-one pairs have a strict reversal (344/6151 swaps), including 68/345 all-nonnegative pairs; 2/19 narrow literal-carrier pairs reverse. Assigned reward and constructed alternatives, not actual counterfactual human feedback or replication of Peng et al. P3 locked unused-game cost gate passed: 722 previously unused train games (no exact round-signature overlap), 4185 episodes, 24259 swaps, 867 episodes with reversals. Noiseless sign-guided certificates label 21174 correctly with zero errors vs 14405 direct labels at matched allocated cost (46.99% gain; 19.16% vs rationale-free direct sensitivity). This is assigned-reward oracle label yield, not measured human efficiency, feasible flight availability or reward/action performance. P4 post-hoc exact local version-space comparison on the same 4185 episodes: sign/worst feedback plus full constraint closure labels 22960/24259 correctly, vs 15859 under matched allocated-budget minimax adaptive direct-only queries (16830 with fixed n+1 budget). Zero issued-label errors; same-transcript closure is classical robust ordinal regression, not a novel inference algorithm. The adaptive budget is hindsight allocated, not a deployable sign-free policy. No independent test or mixed-query optimum. P5 fixed-budget held-out decision gate FAILED: 30 previously inspected eval games, 149 later-round decisions, uniform 390625-point reward grid, six queries maximum. Per-game mean regret direct .25155, fixed sign/worst .24952, mixed entropy .23312; fixed policy failed both the 10% gain gate and minimax sensitivity. Suspend fixed acquisition as a paper candidate; no pilot enlargement or retuning to rescue it. Prior scoped label-yield results retained, not decision-utility evidence. Real feedback cost/feasibility unverified. Both branches are now suspended as manuscript candidates pending genuinely new evidence; all previous negative gates remain.

## Population recourse exploratory baseline (2026-12-01)

[Population recourse](research/POPULATION_RECOURSE.md) addresses an explicit individual-to-cohort guarantee gap in Ganesh et al., arXiv:2611.32543v1 (24 Nov 2026), Sections 5–6. For a single model selected from k iid candidates, sharp marginal-only expected cohort coverage bounds follow from adjacent-integer dependent rounding and nested acceptance events; 60312 integer checks across 4246 finite laws passed. Classical coupling/order-statistics baseline, no novelty claim or original empirical replication. R3 source audit confirmed ElliCE internally constructs paired acceptance matrices but returns aggregate metrics. R4 locked endpoint-transfer diagnostic FAILED the practical gap gate on pinned Banknote data: 31 eligible logistic model instances, selection/evaluation matrices 150x31 and 140x31, 25% variable evaluation validity, yet k=5 expected single-vs-individual oracle gap .00007455 (threshold .05). Validation-risk minimizer and cohort selector both achieve full evaluation acceptance. Raw matrices, coefficients and risks retained in experiments/population_recourse_pilot_result.json. Non-human observed endpoints, reference included, not feasible causal actions or ElliCE replication. Suspend this candidate; no retuning or dataset switching to salvage the gate. Resume only with a real prospective/constrained decision and new evidence beyond direct selection. Prior manuscript candidates remain suspended; this baseline is not an activated paper.

## Living record
- [QUANTUS_BATCH_AUDIT](research/QUANTUS_BATCH_AUDIT.md): pinned-function component test demonstrates first-batch truncation; benchmark impact and novelty unverified.
- External XAI screen: [reorientation](research/XAI_REORIENTATION_V55.md), [explanation utility](research/EXPLANATION_UTILITY_V56.md); no active manuscript.
- External problem screen v5.1–v5.4: [gap](research/GAP_SCREEN_V51.md), [sensor retirement](research/EXTERNAL_PROBLEM_V52.md), [multiplicity](research/MULTIPLICITY_SCREEN_V53.md), [interactive constraints](research/INTERACTIVE_CONSTRAINTS_V54.md). All candidates suspended; fixed linear explanation queries reduce to classical QP.
- [THEORY](research/THEORY.md): definitions, baselines, and retained and corrected results T1--T15.
- [CASHOMON_NORMALIZATION_AUDIT](research/CASHOMON_NORMALIZATION_AUDIT.md): public signed PFI scaling audit, actual empirical impact unknown.
- [RESEARCH_AUDIT_V50](research/RESEARCH_AUDIT_V50.md): replay of fourteen experiments, scoped mathematical audit, and consolidated research decision.
- [JOINT_SUMMARY_IDENTIFICATION](research/JOINT_SUMMARY_IDENTIFICATION.md): sharp joint summary bounds and exact coordinate query complexity.
- [SUMMARY_IDENTIFICATION](research/SUMMARY_IDENTIFICATION.md): sharp threshold interval from separate risk summaries and paired score information.
- [UNKNOWN_DESIGN_DETECTION](research/UNKNOWN_DESIGN_DETECTION.md): detection-only sample bound under hidden parity dependence.
- [DIRECTION_SELECTION_PROTOCOL](research/DIRECTION_SELECTION_PROTOCOL.md) / [DIRECTION_SELECTION](research/DIRECTION_SELECTION.md): matched direction-learning test, invariant full-norm comparator.
- [DIRECT_LEAKAGE](research/DIRECT_LEAKAGE.md): common-risk missing-width witness and exact fixed-design directional test.
- [ADEQUACY_POWER](research/ADEQUACY_POWER.md): prospective Gaussian fixed-design power for predictive adequacy alone.
- [REAL_COVARIATE_NOISE_AUDIT](research/REAL_COVARIATE_NOISE_AUDIT.md): classical fixed-design noise bias and post-hoc diagnosis of v4.2.
- [REAL_COVARIATE_PROTOCOL](research/REAL_COVARIATE_PROTOCOL.md) / [REAL_COVARIATE_RESULTS](research/REAL_COVARIATE_RESULTS.md): locked real-data descriptive pilot, gate failed.
- [RESEARCH_SELECTION](research/RESEARCH_SELECTION.md): consolidated research decisions, direct proof comparison and verified common finite-population oracle.
- [FROZEN_OUTPUT_ADAPTER](research/FROZEN_OUTPUT_ADAPTER.md): exact convex mask evaluation count and constituent-risk overhead for a frozen quadratic backbone.
- [NONLINEAR_MASK_FIS](research/NONLINEAR_MASK_FIS.md): exact nonlinear mask interaction sign thresholds and risk-matched explanation gap.
- [GRS_JOINT_AUDIT](research/GRS_JOINT_AUDIT.md): executed pinned combination generator, joint risk budget limitation and radial normalization control.
- [GRS_COMPONENT_AUDIT](research/GRS_COMPONENT_AUDIT.md): executed SHA-pinned upstream single-mask search and independent dense-control failure.
- [MASK_FAMILY_AUDIT](research/MASK_FAMILY_AUDIT.md): exact singleton FER and rank undercoverage of a published zero-noise mask family.
- [SAMPLING_ADEQUACY](research/SAMPLING_ADEQUACY.md): uniform sampling dimension penalty and marginal coverage versus ranking consensus.
- [METRIC_INVERSION](research/METRIC_INVERSION.md): efficiency-preserving metric inversion control and matched-target check.
- [EXPLANATION_EVALUATION](research/EXPLANATION_EVALUATION.md): standardized exact-SHAP sensitivity mismatch and semantics-aware regression checks.
- [ALLOCATION_TOLERANCE](research/ALLOCATION_TOLERANCE.md): complete top-k allocation recovery and sharp utility-distortion example.
- [CLIPPING_CALIBRATION](research/CLIPPING_CALIBRATION.md): matched tail-dependent clipping rates; exact vs approximate calibration.
- [LOG_LOSS_STABILITY](research/LOG_LOSS_STABILITY.md): directional overlap criterion, exact dual modulus and fixed-law finite-Fisher counterexample.
- [CONSOLIDATION](research/CONSOLIDATION.md): question-based research audit and classification loss counterexamples.
- [SYMMETRY_AUDIT_PROTOCOL](research/SYMMETRY_AUDIT_PROTOCOL.md) / [SYMMETRY_AUDIT_RESULTS](research/SYMMETRY_AUDIT_RESULTS.md): locked sparse-selector diagnostic; standalone gate failed.
- [SYMMETRY_STABILITY](research/SYMMETRY_STABILITY.md): orbit-wise stability ceilings, label preference audit and near-symmetry bound.
- [TRANSITION_BARRIER](research/TRANSITION_BARRIER.md): exploratory continuous sparse-model replacement and exact feature-budget/risk curve.
- [FALSIFICATION_PROTOCOL](research/FALSIFICATION_PROTOCOL.md) / [FALSIFICATION_RESULTS](research/FALSIFICATION_RESULTS.md): locked learned-nuisance study; failed utility gate.
- [SIMULTANEOUS_NORM](research/SIMULTANEOUS_NORM.md): rank-aware simultaneous norm bounds, hybrid certificate, root-n lower scale and oracle diagnostic.
- [RANKING_REPRESENTATION](research/RANKING_REPRESENTATION.md): sharp obstruction size, explicit forbidden-pattern limits and simultaneous confidence regions.
- [JOINT_RANKING](research/JOINT_RANKING.md): exact joint order feasibility, pairwise noncomposition and aggregate certificates.
- [THRESHOLD_IDENTIFIABILITY](research/THRESHOLD_IDENTIFIABILITY.md): oracle-summary separation, weak-direction lower bound and direct norm certificate.
- [FULL_REFERENCE_MARGIN](research/FULL_REFERENCE_MARGIN.md): exact full-L2 ranking margin, misspecification and one-sided score inference.
- [APPROXIMATE_GRAPH](research/APPROXIMATE_GRAPH.md): fourth-order Ising range deficit, uniform degree obstruction and learned local completion bound.
- [GRAPH_COMPLETENESS](research/GRAPH_COMPLETENESS.md): local blanket completion, propagated interaction order and known-law dimension bound.
- [ADAPTIVE_COMPLETENESS](research/ADAPTIVE_COMPLETENESS.md): adaptive dimension budgets, list-decoding lower bound and matched sample rate.
- [MANDATORY_INTERACTIONS](research/MANDATORY_INTERACTIONS.md): sharp interaction-order separation, known-law closure and exact/approximate universal dimension bounds.
- [UNIFORM_COMPLETENESS](research/UNIFORM_COMPLETENESS.md): invariant closure, infinite exact dimension and finite approximate extensions.
- [COMPLETENESS_INFERENCE](research/COMPLETENESS_INFERENCE.md): joint explanation-set loss, full-data testing obstruction and matched classical rate.
- [CLASS_DEPENDENCE](research/CLASS_DEPENDENCE.md): nested-class margin identity, conditional-PFI example, explanation completeness.
- [CONTINUOUS_TRANSPORT](research/CONTINUOUS_TRANSPORT.md): homogeneous loss-law symmetry, continuous-class PFI reversal, affine ellipsoid sufficiency.
- [STATISTICAL_TRANSPORT](research/STATISTICAL_TRANSPORT.md): exact source-dependent modulus, honest adaptation cost, finite-class certificate.
- [APPROXIMATE_TRANSPORT](research/APPROXIMATE_TRANSPORT.md): approximate risk constraints, matched two-parameter modulus, tied active margins.
- [TRANSPORT_AUDIT](research/TRANSPORT_AUDIT.md): review of 39 commits, counterexamples, sharp quadratic transport and validation.
- [NORTH_STAR](research/NORTH_STAR.md): question, successive conjectures, rejections, current replacement.
- [PAPER_SKETCH](research/PAPER_SKETCH.md): archived transport manuscript sketch; all candidates suspended.
- [EXPLANATION_TRANSPORT](research/EXPLANATION_TRANSPORT.md): V1 separation construction and V2--V4.
- [RELATED_WORK](research/RELATED_WORK.md): prior-art screens, including Hsu Theorem 5.4 audit.
- [AGENTS](AGENTS.md): research-record policy.

## Archived topic notes
Retained for the negative results and counterexamples they contain. Not duplicated into THEORY.
- [EXPLANATION_GEOMETRY](research/EXPLANATION_GEOMETRY.md)
- [STRUCTURED_EXPLANATIONS](research/STRUCTURED_EXPLANATIONS.md)
- [EXPLANATION_CERTIFICATES](research/EXPLANATION_CERTIFICATES.md)
- [RISK_EXPLANATION_STABILITY](research/RISK_EXPLANATION_STABILITY.md)
- [THRESHOLD_INFERENCE](research/THRESHOLD_INFERENCE.md)
- [POPULATION_EXPLANATIONS](research/POPULATION_EXPLANATIONS.md)
- [RISK_QUERY_INFORMATION](research/RISK_QUERY_INFORMATION.md)
- [RISK_REPORTS](research/RISK_REPORTS.md)

## Historical status snapshots (2026-12-01)
Common-cap pilot: [common-cap feasibility pilot](research/RESEARCH_SELECTION.md) fit 15 classifiers on Wisconsin data (341/114/114), using empirical marginal group PFI and fixed validation Brier caps +5/+10%. Only two logistic configurations qualify at either cap; no eligible alternative class, so cross-class false consensus is not testable in this pilot. No posthoc retuning or claim of theoretical/clinical validation. Original CASHomon/RID paired arrays not identified; no active manuscript. Earlier negative gates remain binding; resume only on independently motivated decision/cap and matching evidence.

Occurrence-mechanism screen (suspended): [RESEARCH_SELECTION](research/RESEARCH_SELECTION.md) compares Semenova et al. 2023 (ratio versus volume) and Apicella et al. 2026 preprint (controlled training randomness). At fixed population squared-loss excess budget, mean-preserving outcome noise leaves the set and conditional PFI unchanged; relative risk budgets can widen it mechanically. Classical scope distinction, no new training or active manuscript. No further routine screens without new substantive evidence.

Log-loss (closed): [F6/F6-T log-loss completion and ranking threshold](research/LOG_LOSS_STABILITY.md): six-atom exact all-budget affine dimension obstruction, but 60-digit calculation of the minimum risk to break ranking unanimity gives full threshold 4.880733089238819e-5, additive +0.152535%, Fisher-tangent augmented +0.000247701% relative inflation. No practically consequential approximation failure established; constrained convex profiling is the direct comparator. Close loss-completion line as a diagnostic, not a manuscript. All earlier failed gates remain binding. Reopen only on independently motivated unmet requirement and matched evidence; no routine variants.

Latent-variable audit: [latent-variable target audit](research/CLASS_DEPENDENCE.md) returns to B1–B25 and directly compares UNIVERSE's observed-class containment and latent importance drift assumptions (preprint v1). For conditional difference-PFI at Bayes predictors, exact omitted-variable drift equals twice the difference of oracle risk gains; four finite full-support examples verify that zero predictive gain can coexist with reversed importance rankings. This is a classical projection diagnostic, not a new estimator or manuscript. Observed-law explanation completeness cannot recover latent-law importance. Resume only with independently motivated restrictions/data and a nontrivial comparison to direct risk contrasts; earlier failed gates remain.

PDP/human utility (suspended): [PDP and human decision utility screen](research/SAMPLING_ADEQUACY.md) distinguishes mean precision from model spread and directly reviews AAAI 2024 Dissenting Explanations (178 participants, 20 selected reviews). Existing experiment combines alternative prediction and explanation; a matched alternative-prediction-only comparator is needed to isolate attribution utility. Second-opinion and uncertainty-visualization literature already establishes substantial overlap. No feasible human validation or original PDP arrays, no active manuscript; suspend until a concrete task and approved recruitment/validation or matching original evidence is available. No proxy participants or further routine screens. Earlier negative gates remain binding.

Industrial diagnosis (suspended): [industrial diagnosis screen](research/INDUSTRIAL_DIAGNOSIS_SCREEN.md) retrieved six pinned TEP files; descriptive one-run control confirmed weak 3/9/15 detection and poor normal-test calibration. Direct active-diagnosis prior-art review (Agarwal 2022, van Gerwen 2024, robust input design, maintenance-cost-aware TEP paper assigned 2027 issue) establishes substantial overlap with passive-to-active escalation and cost-aware test selection. Extended multi-run TEP dataset metadata located; raw intervention evidence and measured decision constraints unavailable. Industrial diagnosis suspended; no explanation-specific need or active manuscript. Resume only with an independently grounded decision requirement, matching data and a documented baseline limitation, not routine topic/simulation sweeps.

Quantus (suspended): QBA-1/QBA-2 verify first-batch truncation and score instability (0/80 rank reversals) at component level. QBA-3 traces the v0.5.3-to-v0.6.0 regression and 72 external XAIMetrics scores. QBA-4 identifies 10 individually conditional exposures; QBA-5 verifies a designed shared-cohort sampling path and joint denominator bounds (AHU21/ARAMIS20: 70,140,210 under default six-model/240 cap; MetroPT3: 42,84,126,168,210). 48 conditional exposures under shared historical cohort and inspected 0.6.0 assumptions; zero confirmed affected historical scores. Exact LFS label pointers located, bytes unavailable; no active manuscript. Suspend further sweeps; resume only with original LFS objects and historical provenance/reproducible runtime. See QUANTUS_BATCH_AUDIT. Earlier negative gates remain binding. A tested standard-library [cohort verifier](experiments/quantus_cohort_audit.py) is available for network-enabled retrieval; actual original files still not verified. Narrow pooling repair and upstream draft also recorded (96/96 fixed-record regression cases).

Earlier audit:
v5.1: direct CASHomon paper and author-code audit. Unguarded divide-by-max reverses signed PFI ranking when maximum is negative and is undefined at zero; eight exact near-optimal Brier/RMSE fixtures, 45,100 max-absolute scaling order checks. No original vectors, R execution, empirical replication, or evidence of affected published results. Elementary arithmetic diagnostic, no active manuscript. v5.0 replay and all prior failures retained. Stop routine extensions; follow up only on actual raw VIC vectors or specific independently motivated defect/application. See CASHOMON_NORMALIZATION_AUDIT.

To replay the twelve stored JS results from v5.0 in a local checkout: `node experiments/replay_saved_results.mjs` (Node 22 recommended).

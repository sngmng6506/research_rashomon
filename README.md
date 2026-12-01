# Rashomon Effect Research

## Objective
Understand what can and cannot be inferred about explanations from near-optimal predictive models, and what information can resolve ambiguity. Target NeurIPS / ICML / ICLR; venue readiness and novelty are not established.

Theory first; predictive performance is a control or validation, not the primary contribution. Start with linear models, then additive models and broader hypothesis classes only when justified. Prior work on stable sparse GAM feature selection motivates, but does not restrict, the question.

## Living record
- [THEORY](research/THEORY.md): definitions, baselines, and retained and corrected results T1--T15.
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
- [PAPER_SKETCH](research/PAPER_SKETCH.md): honest one-page sketch; no main theorem yet.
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

## Status (2026-12-01)
v4.5: direct directional leakage diagnostic, common cap L_V*+e. A nonzero orthogonal contrast witness implies positive halfwidth deficit without a small-G certificate. Classical t inference under known fixed Gaussian design; 16 population cases, 64 power cells, 1,280,000 simulated pivots. Oracle parity witness power .9285 at d=4,n=32; wrong direction misses positive deficit. Different target from v4.4; no claim of matched efficiency, rank reversal, predictive adequacy, learned witness, real-data trial, full CI or novelty. Local code SHA verified; output JSON reproducible. All previous failed gates retained. See DIRECT_LEAKAGE. No conference readiness.

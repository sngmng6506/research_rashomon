# Rashomon Effect Research

## Objective
Understand what can and cannot be inferred about explanations from near-optimal predictive models, and what information can resolve ambiguity. Target NeurIPS / ICML / ICLR; venue readiness and novelty are not established.

Theory first; predictive performance is a control or validation, not the primary contribution. Start with linear models, then additive models and broader hypothesis classes only when justified. Prior work on stable sparse GAM feature selection motivates, but does not restrict, the question.

## Living record
- [THEORY](research/THEORY.md): definitions, baselines, and retained and corrected results T1--T15.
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
v2.3: B36–B38 give sharp d-1 comparison obstruction size, exponential explicit forbidden-conjunction count in a 2m-feature block family, and one simultaneous score-ellipsoid confidence region for all rank queries with certified nuisance errors. Executed JS checks: 779 deletion cases, 2,044 block orders, 2,420 minimal-pattern deletions, 3,000 support inequalities. No independent full checkout/CI, empirical benchmark or coverage simulation. Direct EXAGREE and robust ordinal regression HTML sections confirm generic ranking feasibility overlap; OpenReview PDF blocked and no full Appendix D audit. Classical mechanisms; novelty unverified. Next: concrete statistical improvement over B38 for weak directions/low effective rank, or consolidate. See RANKING_REPRESENTATION and NORTH_STAR.

# Rashomon Effect Research

## Objective
Understand what can and cannot be inferred about explanations from near-optimal predictive models, and what information can resolve ambiguity. Target NeurIPS / ICML / ICLR; venue readiness and novelty are not established.

Theory first; predictive performance is a control or validation, not the primary contribution. Start with linear models, then additive models and broader hypothesis classes only when justified. Prior work on stable sparse GAM feature selection motivates, but does not restrict, the question.

## Living record
- [THEORY](research/THEORY.md): definitions, baselines, and retained and corrected results T1--T15.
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
v1.2: full homogeneous linear loss-vector laws identify the symmetrized data law, not its means; explicit common-conditional PFI reversal extends to a continuous class. Full affine positive-tolerance Rashomon ellipsoid equality instead identifies all difference-PFI maps (full rank, fixed coordinates). Executed JS checks: 181 populations, 1,448 pointwise identity cases, 10 reversal configurations; no independent full checkout/CI. Classical mechanisms, novelty unverified. Suspend generic transport as primary contribution; next investigate model-class dependence of consensus under nested classes with equal/nearly equal optimum risk, after prior-art audit. See CONTINUOUS_TRANSPORT and NORTH_STAR.

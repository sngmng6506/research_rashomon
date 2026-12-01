# Rashomon Effect Research

## Objective
Understand what can and cannot be inferred about explanations from near-optimal predictive models, and what information can resolve ambiguity. Target NeurIPS / ICML / ICLR; venue readiness and novelty are not established.

Theory first; predictive performance is a control or validation, not the primary contribution. Start with linear models, then additive models and broader hypothesis classes only when justified. Prior work on stable sparse GAM feature selection motivates, but does not restrict, the question.

## Research record
- [THEORY](research/THEORY.md): definitions, exact baseline, counterexamples, open questions.
- [RELATED_WORK](research/RELATED_WORK.md): closest prior art, overlaps, novelty gates.
- [EXPLANATION_GEOMETRY](research/EXPLANATION_GEOMETRY.md): exact joint sets, invariant contrasts, support counterexample.
- [STRUCTURED_EXPLANATIONS](research/STRUCTURED_EXPLANATIONS.md): partition obstruction, additive sufficiency, sparse disjunctions.
- [EXPLANATION_CERTIFICATES](research/EXPLANATION_CERTIFICATES.md): support duality, full-rank sparse counterexample, witness completeness.
- [RISK_EXPLANATION_STABILITY](research/RISK_EXPLANATION_STABILITY.md): sparse boundary counterexample, estimation impossibility, stable disagreement threshold profile.
- [THRESHOLD_INFERENCE](research/THRESHOLD_INFERENCE.md): paired confidence bounds, local reduction, local and worst-case lower bounds.
- [POPULATION_EXPLANATIONS](research/POPULATION_EXPLANATIONS.md): joint loss-law nonidentifiability of PFI, reverse boundary lower bound, joint tolerance bands.
- [RISK_QUERY_INFORMATION](research/RISK_QUERY_INFORMATION.md): moment estimability, risk probes, bounded-error oracle width rate and shared-sample caveat.
- [RISK_REPORTS](research/RISK_REPORTS.md): exact risk-query count, deterministic rounding caveat, closed query branch.
- [EXPLANATION_TRANSPORT](research/EXPLANATION_TRANSPORT.md): risk-invisible covariate shift and unanimous claim reversal; claim stability strictly stronger than membership stability.
- [AGENTS](AGENTS.md): compact research-record policy.

## Status (2026-12-01)
Theory v0.9/v0.9a: exact all-linear-PFI risk-query count via factorial design; deterministic quantization may be flat or reveal curvature through adaptive threshold search. Restricted risk-query track rejected as primary novelty. Full-data covariate shift: exact candidate-loss law and Rashomon membership can be preserved while all good models reverse a group PFI ranking (V1). Claim transport under TV-bounded shifts requires source margin Omega(delta) and is order-wise sharp; additive + group-restricted shifts allow replacement by delta_G. Membership stability (Hsu ICML 2026, RID) does not imply claim stability (V4). Local checks: `python experiments/risk_report.py`, `python experiments/shift_claim.py`. Novelty not established; no empirical benchmark or conference readiness.

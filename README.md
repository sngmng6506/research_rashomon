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
- [AGENTS](AGENTS.md): compact research-record policy.

## Status (2026-12-01)
Theory v0.7: identical joint candidate-loss distributions can conceal different PFI disagreement thresholds even with full-rank bounded features. Full-data uniform estimation also fails at an explanation eligibility boundary. Joint tolerance bands are classical; MCR/RID already handle population-dependent descriptors. `python experiments/joint_pfi.py`: 99 exact rational populations passed locally. Next: minimal observable information for PFI disagreement and sufficiency conditions; reject generic moment algebra as main novelty. No empirical benchmark or conference readiness established.

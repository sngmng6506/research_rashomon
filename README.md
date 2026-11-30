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
- [AGENTS](AGENTS.md): compact research-record policy.

## Status (2026-11-30)
Theory v0.5: fixed-tolerance explanation width can jump even in full-rank sparse regression; derived a two-point uniform estimation lower bound. Disagreement thresholds and integrated width are stable under risk perturbations, but classical level-set/MCR overlap prevents generic novelty claims. `python experiments/tolerance_profile.py`: 200 finite-class profiles and 9 rational boundary cases passed locally. Next: instance-dependent threshold inference with matching lower/upper guarantees and proof-level prior-art comparison. No empirical benchmark or conference readiness established.

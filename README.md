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
- [AGENTS](AGENTS.md): compact research-record policy.

## Status (2026-11-30)
Theory v0.6: finite-class threshold inference admits local paired-loss reduction and variance lower bound under separation; a competing-witness star example has matched worst-case log(K) complexity. `python experiments/threshold_complexity.py`: 291 finite graphs and 12 exact mixture enumerations passed locally. Generic finite-class min/max inference suspended as primary novelty due to classical overlap. Next: population-dependent explanation distances, joint risk/explanation boundaries, explanation-specific identifiability; compare MCR descriptor corrections. No empirical benchmark or conference readiness established.

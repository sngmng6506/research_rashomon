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
- [AGENTS](AGENTS.md): compact research-record policy.

## Status (2026-11-30)
Theory v0.4: support necessity reduces to classical hypergraph duality. Derived robust sparse full-rank examples with exponential explicit clause gaps and exact witness completeness for unanimity sampling. Algebra check: `python experiments/support_duality.py` (NumPy), 28 covariance instances pass. Generic representation/dualization suspended as main novelty. Next: risk-to-explanation stability under model-class and loss assumptions beyond regular quadratic neighborhoods; audit existing modulus and singular learning theory. No empirical benchmark, novelty or venue readiness established.

# Rashomon Effect Research

## Objective
Understand what can and cannot be inferred about explanations from near-optimal predictive models, and what information can resolve ambiguity. Target NeurIPS / ICML / ICLR; venue readiness and novelty are not established.

Theory first; predictive performance is a control or validation, not the primary contribution. Start with linear models, then additive models and broader hypothesis classes only when justified. Prior work on stable sparse GAM feature selection motivates, but does not restrict, the question.

## Research record
- [THEORY](research/THEORY.md): definitions, exact baseline, counterexamples, open questions.
- [RELATED_WORK](research/RELATED_WORK.md): closest prior art, overlaps, novelty gates.
- [EXPLANATION_GEOMETRY](research/EXPLANATION_GEOMETRY.md): exact joint sets, invariant contrasts, support counterexample.
- [STRUCTURED_EXPLANATIONS](research/STRUCTURED_EXPLANATIONS.md): partition obstruction, additive sufficiency, sparse disjunctions.
- [AGENTS](AGENTS.md): compact research-record policy.

## Status (2026-11-30)
Theory v0.3: exact invariant-group partition criterion and four-feature crossing counterexample derived; generic grouping and network geometry rejected as novelty. Pairwise marginals suffice for squared additive risk; convexification loses sparse disjunctive claims. Candidate: meaningful compact overlapping/disjunctive certificates with representation limits. Novelty unverified; next audit combinatorial and sparse explanation prior art. No empirical evaluation or venue readiness claimed.

# Rashomon Effect Research

## Objective
Understand what can and cannot be inferred about explanations from near-optimal predictive models, and what information can resolve ambiguity. Target NeurIPS / ICML / ICLR; venue readiness and novelty are not established.

Theory first; predictive performance is a control or validation, not the primary contribution. Start with linear models, then additive models and broader hypothesis classes only when justified. Prior work on stable sparse GAM feature selection motivates, but does not restrict, the question.

## Research record
- [THEORY](research/THEORY.md): definitions, exact baseline, counterexamples, open questions.
- [RELATED_WORK](research/RELATED_WORK.md): closest prior art, overlaps, novelty gates.
- [EXPLANATION_GEOMETRY](research/EXPLANATION_GEOMETRY.md): exact joint sets, invariant contrasts, support counterexample.
- [AGENTS](AGENTS.md): compact research-record policy.

## Status (2026-11-30)
Initial classical linear results recorded. Generic claim acquisition suspended after decision-region learning overlap. Exact finite-domain explanation geometry and an off-support Shapley counterexample derived; classical ingredients, novelty unverified. Next: structured/nonlinear classes, meaningful joint contrasts beyond Shapley efficiency, and nearest prior-art audit. No experiments or conference readiness claimed.

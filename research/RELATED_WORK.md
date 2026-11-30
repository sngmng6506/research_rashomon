# Related work — initial screen, 2026-11-30

Scope: abstracts/landing pages screened; full-paper theorem and proof audit pending. No claim of a comprehensive search.

| Work | Overlap / implication |
|---|---|
| [Fisher et al., JMLR 2019](https://jmlr.org/papers/v20/18-760.html) | Model class reliance and finite-sample inference; explanation ranges are not new. |
| [TreeFARMS, NeurIPS 2022](https://papers.nips.cc/paper_files/paper/2022/hash/5afaa8b4dd18eb1eed055d2d821b58ae-Abstract-Conference.html) | Whole sparse-tree Rashomon set; exact exploration itself is established. |
| [Rashomon Capacity, NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/ba4caa85ecdcafbf9102ab8ec384182d-Abstract-Conference.html) | Predictive multiplicity metrics. |
| [RID, NeurIPS 2023](https://arxiv.org/abs/2309.13775) | Distribution of reliance over good models and data variability. |
| [Laberge et al., JMLR 2023](https://www.jmlr.org/beta/papers/v24/23-0149.html) | Universal attribution statements and partial orders; claim consensus is already studied. Highest-priority overlap. |
| [Sparse GAM Rashomon sets](https://pmc.ncbi.nlm.nih.gov/articles/PMC11018320/) | Approximate set exploration and variable importance for GAM; directly overlaps thesis extension. |
| [Anatomy of the Rashomon Effect, 2026 preprint](https://arxiv.org/abs/2601.06730) | Statistical, structural, procedural sources; taxonomy alone is not novel. |
| [Double-Edged Nature, ICML 2026](https://proceedings.mlr.press/v306/hsu26a.html) | Multiplicity and trustworthiness. |
| [UNIVERSE, AISTATS 2026](https://proceedings.mlr.press/v300/donnelly26a.html) | Variable importance with hidden confounding; causal limitations must be respected. |
| [Practical and Efficient Sampling, AISTATS 2026](https://proceedings.mlr.press/v300/li26a.html) | Attribution-diverse Rashomon sampling; more efficient sampling alone is not our target. |
| [UNREAL, 2025 preprint](https://arxiv.org/abs/2503.06770), [REALITrees, 2026 preprint](https://arxiv.org/abs/2603.22750) | Active learning via near-optimal model committees; predictive acquisition not a new concept. |
| [Evaluating the Ability of Explanations to Disambiguate Models, 2026 preprint](https://arxiv.org/abs/2601.08703) | Explanation quality and disambiguation of near-optimal models; audit whether proposed information task overlaps. |
| [Classical c-optimal designs](https://doi.org/10.1016/S0378-3758%2801%2900289-0), [correlated observations](https://pmc.ncbi.nlm.nih.gov/articles/PMC3106301/) | Linear contrast estimability and information-optimal acquisition; exact linear width and single-contrast acquisition are baseline mathematics. |

## Rejection gates
- New name for a range, ranking consensus, constrained risk gap, or a classical design criterion -> reject.
- Claim that more sampled models prove population consensus -> reject.
- Performance-only gain or arbitrary model-specific regularizer -> reject as primary contribution.
- Candidate must survive full-paper audit, establish a precise new question and exhibit a case where established methods are insufficient. Prefer an impossibility/achievability pair or a meaningful general theorem over ad hoc architecture.

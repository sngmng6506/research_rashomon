# v5.1 — External gap screen (2026-12-01)
Status: preliminary literature screen; zero active paper candidates. v5.0 negative gates remain binding. No new theorem, empirical experiment, or claim of novelty.

## Retrieved literature and overlap
- Fisher et al., JMLR 2019, MCR: within-class reliance ranges; explicitly discusses dropping features at low cost when upper reliance is low. https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/
- TreeFARMS, NeurIPS 2022: exhaustive sparse-tree Rashomon sets and MCR. https://pmc.ncbi.nlm.nih.gov/articles/PMC10544768/
- Laberge et al., JMLR 2023: partial orders of feature importance across good models. https://www.jmlr.org/beta/papers/v24/23-0149.html
- RID, NeurIPS 2023: data/model multiplicity and stable importance distributions. https://papers.nips.cc/paper_files/paper/2023/hash/1403ab1a427050538ec59c7f570aec8b-Abstract-Conference.html
- McTavish et al., ICML 2025: predictive equivalence, missing features, importance and prediction cost. https://proceedings.mlr.press/v267/mctavish25a.html
- Li et al., AISTATS 2026: efficient sampling for functional explanation range. https://proceedings.mlr.press/v300/li26a.html
- DIVERSE, ICLR 2026: FiLM/CMA-ES search for diverse predictions. https://proceedings.iclr.cc/paper_files/paper/2026/hash/6a1c623caab6554e6a860186a011bc4d-Abstract-Conference.html
- Ewald et al., CASHomon, ECML-PKDD 2026: cross-class/hyperparameter Rashomon sets and importance variability. https://arxiv.org/abs/2603.15321 ; https://anguilla.dbs.ifi.lmu.de/publications/ebf%2B26/
- Thackshanaramana, arXiv 2026-03-16 (preprint, not established peer-reviewed result): class-dependent attribution disagreement and reliability diagnostic. https://arxiv.org/abs/2603.15821 . Its empirical label agreement is not equality of real-valued prediction functions; do not inherit its causal/structural claims without proof review.
- Williamson et al., JASA 2023: algorithm-agnostic oracle predictiveness contrast after feature removal, with inference. https://pmc.ncbi.nlm.nih.gov/articles/PMC10652709/

## Disposition
Reject broad "explanation disagreement exists", "class choice affects explanation", "expand model classes", and "feature removal importance" as stand-alone novelty claims. B1–B25's exact preservation target is not automatically equivalent to these works, but proof-level novelty and an unmet external need are not established. No exhaustive search or full proof review.

## One external application to screen (not activated)
Permanent sensor retirement in a manufacturing monitoring pipeline: an operator must choose which sensors can be removed while retaining acceptable prediction loss after retraining. This is a proposed application, not evidence that a plant has this problem. Fixed-model PFI and conditional replacement PFI are not the retrained risk target, and neither is a causal effect of physically removing a sensor. The target for a subset S is the best attainable predictive risk using remaining sensors minus the full-feature optimum, under a common deployment distribution. Use actual acquisition costs and tolerable loss only when independently documented. Candidate decision: removal vs keep vs defer. Wrong removal costs, missed savings, and uncertainty matter, not simply a wider explanation range.

Strong comparators: direct nested retraining with identical search budgets and independent test split; oracle/algorithm-agnostic variable importance; MCR upper bound under matched semantics when applicable; predictive-equivalence/missing-feature methods; multi-class CASHomon. Do not compare PFI and retraining as if they estimated the same quantity. Permanent feature removal differs from test-time missingness and intervention.

Gate A: independently documented operational requirement, public data with suitable measurement groups, and defensible cost/risk constraints; otherwise stop.
Gate B: show why direct retraining or existing population importance is inadequate (e.g. documented model-fit budget and many candidate subsets); otherwise stop.
Gate C: explain how B1–B25 provides a target-matched advantage not already available; no theorem expansion before A/B.
Only then freeze datasets, split, loss tolerance, compute budget, decision error, uncertainty, baselines and stopping rule before inspecting outputs. No thresholds invented for a nonexistent application. All three v5.0 failures stay rejected. No experiment or CI run in v5.1. Literature review used abstracts/available HTML and selected text, not complete proofs. No manuscript candidate activated.

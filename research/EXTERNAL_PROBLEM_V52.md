# v5.2 — External problem validation (2026-12-01)
Disposition: suspend sensor-retirement candidate. No new theorem, experiment, or active manuscript. Preserve v5.0 negative gates.

## External need and comparators
Industrial cost reduction is documented, but permanent physical removal is not equivalent to virtual metrology (replacing output inspection) or input feature filtering.
- VM system, 2009: https://www.sciencedirect.com/science/article/pii/S0957417409004746
- Dynamic sparse PCA, 2024: explicitly targets fewer input sensors, sensor cost and interpretability. https://doi.org/10.1016/j.eswa.2024.123995
- Thin-film VM, 2025: industrial validation and cost reduction. https://www.sciencedirect.com/science/article/pii/S1474034625006408
- Ultrasonic metal welding sensor/feature/time selection, 2026: cost-aware GA and adaptation, reported feature-pool reduction 96.8–99.4% (not physical sensor reduction). https://experts.illinois.edu/en/publications/sensor-and-feature-selection-for-cost-and-time-efficient-online-m/
- Convex sensor selection with performance bound under linear estimation assumptions: https://web.stanford.edu/~boyd/papers/sensor_selection.html
- Cost-sensitive random forest: https://www.sciencedirect.com/science/article/pii/S0950705115004372
- Subset performance simulation without retraining: https://pubmed.ncbi.nlm.nih.gov/26812738/
- Concrete autoencoders, ICML 2019 (reconstruction not necessarily task risk): https://proceedings.mlr.press/v97/balin19a
- Budget-constrained forward/GA selection: https://pmc.ncbi.nlm.nih.gov/articles/PMC6986087/
- Cheap knockoffs (selection/FDR not equivalent to optimal removal risk): https://pmc.ncbi.nlm.nih.gov/articles/PMC10798788/
- Surrogate-assisted evolutionary selection: https://pubmed.ncbi.nlm.nih.gov/37018667/
- ROCCHC, 2018: competing CART models across sensor subsets, real feature costs, cost-aware classifier decision space. https://proceedings.mlr.press/v88/meekins18a.html
- SAGE, NeurIPS 2020: Section 2.1 explicitly distinguishes conditional restriction of a fixed predictor from universal optimal subset predictive power; Section 2.3 discusses retrained ablation and redundancy/complementarity. https://arxiv.org/abs/2004.00668
- FastSHAP: amortized mask-conditioned surrogate for original model, not automatically Bayes subset risk. https://pmc.ncbi.nlm.nih.gov/articles/PMC13693993/

## Dataset feasibility (metadata only)
SECOM (UCI 179): 1567 examples, 591 features, 104 failures according to UCI description; no verified sensor-to-hardware grouping or costs. Cannot equate column count with removable hardware count. https://archive.ics.uci.edu/dataset/179/secom
Hydraulic condition monitoring (UCI 447): 2205 cycles, named physical/derived channels, four component condition targets. No verified prices, independent production deployment or cost constraints. Derived channels need dependency tracking. https://doi.org/10.24432/C5CW21
ROCCHC actuator example: paper reports real feature costs; associated raw data and deployment constraints not verified available. Do not label public dataset acquired.
NHANES example in cheap knockoffs: expert-assigned cost scores, not measured manufacturing cost.
No datasets downloaded or experiments run. Some UCI HTML fetches returned 502; metadata search excerpts and DOI used.

## Target audit (standard identity, not new theorem)
For squared population loss, m=E[Y|X], P_S f=E[f|X_S]. R(P_S f)-R*(S)=||P_S(f-m)||² <= ||f-m||² = R(f)-R*(D), by tower property, orthogonality and conditional expectation contraction. This is a uniform population approximation bound for all S, not an estimated confidence bound and not a guarantee for an approximate conditional model or fixed restricted hypothesis class. If m known, one predictor plus exact conditional projections already yields all optimal subset risks. SAGE's model/universal distinction directly overlaps; no Rashomon set is needed for this identity. No claim of novelty. Conditional estimation may still be costly, but no documented operational evidence that it beats direct retraining here.

## Gate decision
A: PARTIAL — general industrial need exists; specific permanent-removal requirements, costs and deployment loss thresholds not verified.
B: NOT MET — no demonstrated retraining bottleneck under a real budget or inadequacy of existing methods.
C: NOT MET — no necessary B1–B25 contribution to the target; classical projection and SAGE overlap.
No locked empirical protocol activated. Do not manufacture costs or change target to revive candidate. Resume only if new external evidence establishes constraints and comparator failure. Next possible research direction: look for a different externally motivated XAI requirement specifically involving multiple admissible explanations, rather than forcing a single optimal-risk feature selection problem into Rashomon theory. Literature screen is selective; not a systematic review or proof-level novelty exclusion.

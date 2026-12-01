# v5.3 — Model multiplicity problem discovery (2026-12-01)
Status: selective external literature screen; no active paper candidate or new experiment. All v5.0 gates remain binding; v5.2 sensor retirement stays suspended.

## Recent literature and disposition
1. ElliCE, NeurIPS 2025, robust recourse over ellipsoidal Rashomon approximation. https://proceedings.neurips.cc/paper_files/paper/2025/hash/b34efa1182a3f96b2bc4cd844238ee31-Abstract-Conference.html
2. Hsu et al., NeurIPS 2025 Datasets and Benchmarks, trustworthy tree selection across seven individual metrics; not a proof that every joint requirement is feasible. https://proceedings.neurips.cc/paper_files/paper/2025/hash/c914b154c323d4d6c681d09dd679438c-Abstract-Datasets_and_Benchmarks_Track.html
3. Jain et al., FAccT 2025, allocation multiplicity and incomplete recovery of equal-utility allocations. https://doi.org/10.1145/3715275.3732138
4. Haghighat et al., AAAI 2026, reducing predictive multiplicity via correction, patching, reconciliation. https://arxiv.org/abs/2601.09071
5. Hsu et al., ICML 2026, reactive robustness and privacy trade-off, stability under small distribution shifts under stated assumptions. https://proceedings.mlr.press/v306/hsu26a.html
6. Li et al., AISTATS 2026, efficient explanation-range sampling (FER). https://proceedings.mlr.press/v300/li26a.html
7. Ewald et al., ECML-PKDD 2026, CASHomon cross-model-class sets. https://anguilla.dbs.ifi.lmu.de/publications/ebf%2B26/
8. Rawal et al., Jan 2026 preprint, AXE model-relativist explanation evaluation and fairwashing detection; overlaps H/I but not established theorem equivalence. Earlier reviewed extended work: https://doi.org/10.1145/3715275.3732219 ; https://arxiv.org/abs/2601.08703
9. Spieker et al., June 2026 preprint, five metamorphic relations for faithfulness without attribution ground truth, two regression benchmarks. https://arxiv.org/abs/2606.06056
10. Rudin et al., HDSR 2025, user-guided interpretable models; explicitly identifies repeated reformulation/reoptimization when requirements emerge interactively and asks about more efficient or complete Rashomon representations. https://hdsr.mitpress.mit.edu/pub/m3fppgon/release/1
11. Zhong et al., Exploring and Interacting with the Set of Good Sparse Generalized Additive Models, 2023 online / 2024 issue: ellipsoidal approximation, importance range, monotonicity, requested shape projection; appendix demonstrates simultaneous monotonic constraints. https://pmc.ncbi.nlm.nih.gov/articles/PMC11018320/

Do not claim novelty for robust recourse, allocation diversity, explanation evaluation without ground truth, broad trustworthy model selection, user-guided model editing, or explaining model disagreement. No full proof-level equivalence or impossibility conclusion follows from this screen.

## One narrow external requirement to investigate, not activate
Interactive model selection when an expert's explanation requirements are revealed after initial training, based on the documented interaction bottleneck (sources 10–11). Distinguish an individual model's faithful explanation from the set of attainable explanations. For a fixed common absolute risk budget, model class and explanation map E, users may ask if there exists a *single* admissible model satisfying a conjunction Q(E(f)). Desired answer: a feasible witness, a verified infeasibility result, or unknown. Do not infer infeasibility from a finite sample; individually feasible constraints may not be jointly feasible. This observation is standard and not a new theorem. A negative result is conditional on the declared class/risk/data, not a universal scientific claim.
Potential B1–B25 connection: preserve the joint explanation image for a specified family of linear functionals in the existing squared population-risk/closed linear-space setting, not arbitrary SHAP, nonlinear classifiers, or all preferences. Direct constrained optimization can already solve many of these queries (source 11); no advantage established. A compressed image also requires witness reconstruction to support deployment. Explanation constraints are preferences, not causal facts.

## Gates
A: PARTIAL. Published motivation for interaction bottleneck; no independent measurement of actual multi-query costs or false infeasibility outcomes in a workflow.
B: NOT MET. No demonstrated failure of direct constrained optimization, exact finite enumeration, GAM ellipsoids, or FER sampling under matched scope. Compare exact feasible sets before claiming approximation failure; approximation uncertainty differs from finite-sample uncertainty.
C: NOT MET. No proof-level novelty or necessary B1–B25 advantage. Existing results use ideal population assumptions; do not reopen v2.5 or v4.2 as a new claim.
Next and only proposed check: read source 11 sections 3–5/appendix and source 10 references, match the precise optimization target against B1–B25 and classical parametric QP / reduced-basis methods. If target reduces to standard projection/optimization or no practical requirement emerges, close candidate, not another theorem series. A documented external query workload and cost would be required before any locked experimental protocol. Literature sources are selected abstracts and accessible HTML sections, not exhaustive search. No data, code, experiments, or CI in v5.3.

# Related work — initial screen, 2026-11-30

Scope: abstracts/landing pages screened; full-paper theorem and proof audit pending. No claim of a comprehensive search.

| Work | Overlap / implication |
|---|---|
| [Fisher et al., JMLR 2019](https://jmlr.org/papers/v20/18-760.html) | Model class reliance and finite-sample inference; explanation ranges are not new. |
| [TreeFARMS, NeurIPS 2022](https://papers.nips.cc/paper_files/paper/2022/hash/5afaa8b4dd18eb1eed055d2d821b58ae-Abstract-Conference.html) | Whole sparse-tree Rashomon set; exact exploration itself is established. |
| [Rashomon Capacity, NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/ba4caa85ecdcafbf9102ab8ec384182d-Abstract-Conference.html) | Predictive multiplicity metrics. |
| [RID, NeurIPS 2023](https://arxiv.org/abs/2309.13775) | Distribution of reliance over good models and data variability. Membership or reliance variation is not unanimous claim stability. |
| [Laberge et al., JMLR 2023](https://www.jmlr.org/beta/papers/v24/23-0149.html) | Universal attribution statements and partial orders; claim consensus is already studied. Highest-priority overlap. |
| [Sparse GAM Rashomon sets](https://pmc.ncbi.nlm.nih.gov/articles/PMC11018320/) | Approximate set exploration and variable importance for GAM; directly overlaps thesis extension. |
| [Anatomy of the Rashomon Effect, 2026 preprint](https://arxiv.org/abs/2601.06730) | Statistical, structural, procedural sources; taxonomy alone is not novel. |
| [Double-Edged Nature, ICML 2026](https://proceedings.mlr.press/v306/hsu26a.html) | Theorem 5.4 is membership inclusion under small KL covariate shift, not explanation-claim transport. |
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

## Second screen: reject generic acquisition and off-manifold rediscovery
- [Fisher et al., full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/), Proposition 7 discussion: Rashomon sets already turn finite-sample inference into constrained in-sample optimization. Generic claim-gap certification is baseline.
- [Decision Region Determination, AISTATS 2014](https://proceedings.mlr.press/v33/javdani14.html): overlapping decision regions and cost-aware hypothesis tests. Finite explanation claim acquisition reduces to this when hypotheses are fixed and observations follow its assumptions; binary claim is an equivalence-class problem.
- [REALITrees, PMLR 337](https://proceedings.mlr.press/v337/nguyen26a.html): published landing page supersedes preprint-only reference above; prediction-oriented committee construction.
- [Yeh et al., AISTATS 2022](https://proceedings.mlr.press/v151/yeh22a.html) and [Taufiq et al., AISTATS 2023](https://proceedings.mlr.press/v206/taufiq23a.html): off/low-density perturbation and robust Shapley value functions are known. Changing attribution semantics to avoid off-support evaluations alone is not a new contribution.
- [Impossibility theorems for feature attribution](https://pmc.ncbi.nlm.nih.gov/articles/PMC10786278/): limitations of complete linear explanations when inferring model behavior. Need compare exact assumptions and direction of inference.
- [Kernel-based off-policy estimation without overlap](https://arxiv.org/abs/2301.06240): nonasymptotic minimax linear functional estimation and modulus of continuity. Riesz/overlap bounds alone are classical or closely overlapping.
- [Variable Importance Without Impossible Data](https://www.annualreviews.org/content/journals/10.1146/annurev-statistics-040722-045325): cohort-based alternative to impossible inputs.
Scope: publisher abstracts/landing pages and relevant full-text MCR passage checked; full theorem-by-theorem audit of all papers remains pending. No comprehensive novelty conclusion.

## Third screen: structured explanations
- [Identifiability constraints in GAMs](https://doi.org/10.1002/cjs.11786): identifiability and concurvity; additive-basis rank analysis is established.
- [Partial Order in Chaos](https://www.jmlr.org/papers/v24/23-0149.html): reports grouped correlated features to restore consensus (Figure 3 discussion); generic grouping rejected.
- [The most important features in GAMs might be groups of features](https://www.nature.com/articles/s41598-026-43928-4): group importance in GAMs; distinguish absolute aggregate importance from signed local invariant sums.
- [Fixed-effect regressions on network data](https://doi.org/10.3982/ECTA14605), [network flows and TWFE](https://cleeyu.orie.cornell.edu/Unifying_DID_TWFE_Network_Flows.pdf): graph connectivity and effective resistance are established in additive fixed-effects problems.
- [Exploring and Interacting with the Set of Good Sparse GAMs](https://pmc.ncbi.nlm.nih.gov/articles/PMC11018320/): support-specific ellipsoids and union approximation; simple extension to sparse sets not novel.
- [Alternative feature selection with user control](https://doi.org/10.1007/s41060-024-00527-8), [Bayesian subset selection](https://pmc.ncbi.nlm.nih.gov/articles/PMC10723825/): alternative feature sets are already studied; audit before claiming novelty for disjunctive support claims.
Publisher pages/search excerpts screened; full theorem audit pending. S2/S3 are candidate obstruction results, not novelty established.

## Fourth screen: support certificates
- [Eiter, Gottlob, Makino, SIAM J. Comput.](https://doi.org/10.1137/S009753970240639X) and [recent dualization results](https://www.sciencedirect.com/science/article/pii/S0166218X24004542): minimal transversal enumeration and prime monotone CNF/DNF duality already established; exponential explicit representation gap is classical.
- [Alternative feature selection with user control](https://doi.org/10.1007/s41060-024-00527-8) and [Bayesian subset selection](https://pmc.ncbi.nlm.nih.gov/articles/PMC10723825/): competing good supports are already studied; support enumeration alone is insufficient novelty.
- [Practical and Efficient Rashomon Set Sampling](https://proceedings.mlr.press/v300/li26a.html): attribution-diverse small samples; C4 limits only exact universal positive support-query certificates inferred by unanimity, not the paper's stated sampling goal.
Decision: suspend generic representation/dualization as main direction. These sources were screened at abstract/landing-page level; no comprehensive proof-level novelty audit.

## Fifth screen: statistical tolerance boundaries
- [MCR, JMLR 2019, full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/), Proposition 7 and outer/inner bounds: tolerance inflation and inference for general functionals are established. R4/R5 are baseline, not superiority claims.
- [When Does Model Multiplicity Affect Prediction Intervals?, UAI 2026](https://proceedings.mlr.press/v337/nguyen26c.html): minimax phase transition for prediction interval width. Different target from explanation disagreement, but threshold language alone is not novel.
- [Set Identification, Moment Restrictions, and Inference](https://www.annualreviews.org/content/journals/10.1146/annurev-economics-063016-103658), [level-set plug-in consistency](https://www.cambridge.org/core/journals/econometric-theory/article/abs/consistency-of-plugin-estimators-of-upper-contour-and-level-sets/35BEA3CF3F4A2DC99A1B60AC1F7AAADF): level-set inference and boundary instability have established theory.
- [Stability of persistence diagrams](https://scholars.duke.edu/publication/696545): sublevel perturbation stability is classical; R4 does not use persistent homology.
- [Impact of Stochasticity on the Rashomon Effect, 2026 preprint](https://arxiv.org/abs/2609.32934): solution-space, predictive and decision-basis multiplicity need not align.
Scope: MCR relevant full-text excerpt and publisher/abstract records checked; proof-level systematic comparison pending. Do not claim a novel threshold estimator yet.

## Sixth screen: local and competing-witness inference
- [Fisher et al., MCR full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/#S12), Section 5.1 Proposition 7 and Appendix B.6: fixed-reference descriptor range CI, using fixed population extremizers and one-sided Hoeffding rather than uniform control over the entire class. Fixed tolerance range and best-relative disagreement threshold are different targets. Proposition 7 explicitly notes that unknown population-dependent descriptors require additional correction. Full text relevant section and proof excerpt inspected; no general superiority claim.
- [Maurer and Pontil, COLT 2009](https://arxiv.org/abs/0907.3740), Theorem 4: sample-variance sensitive concentration; I1 is a direct application to paired loss differences.
- [Shapiro, 1993](https://doi.org/10.1287/moor.18.4.829) and [Fang and Santos, 2019](https://doi.org/10.1093/restud/rdy049): directional differentiability and inference for nonsmooth optimization/statistical functionals; finite min/max delta method is established, naive bootstrap at ties not generally valid. Landing pages/abstracts screened.
- I4 reduces to classical minimum-of-means and sparse mixture testing; no novelty for the generic minimax rate. A specific attribution-sensitive problem must differ from these standard constructions.

## Seventh screen: population-dependent explanation
- [Fisher et al., JMLR 2019, full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/), Section 3.1, Proposition 7, Appendix A.5: difference-based MR, independent switching and U-statistic inference are explicit; Proposition 7 explicitly requires correction for population-dependent descriptors. Relevant full-text passages checked. J3 is a direct elementary confidence-set construction, not a replacement for MCR.
- [RID, NeurIPS 2023](https://arxiv.org/abs/2309.13775): incorporates variation across models and data; abstract screened. Generic joint uncertainty is not novel.
- [Hooker et al., Statistics and Computing 2021](https://doi.org/10.1007/s11222-021-10057-z): unconditional permutation may extrapolate under feature dependence; publisher abstract/excerpts screened. J1 fixes global linear predictors and compares observational *loss-vector* experiments, not unknown model extensions or causal importance; correlation is still present. No claim this obstruction has not been studied elsewhere.
Decision: retain loss-equivalence example as a concrete separation; no superiority over full-data MCR/RID. Audit statistical sufficiency and prior model-reliance coefficient formulas before pursuing a minimal-information theorem.

## Eighth screen: information-restricted risk queries
- [Fisher et al., JMLR 2019, Proposition 15 and proof B.8](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/): population covariance formula for MR and additive generalization are explicit. Read the statement and proof expansion. M2 is an equivalent risk-query identity, not a new PFI formula.
- [SAS estimable functions](https://support.sas.com/documentation/cdl/en/statug/66859/HTML/default/statug_intromod_sect042.htm): classical row-space characterization. M1 is a direct application.
- [Adaptive finite-difference interval estimation for noisy derivative-free optimization](https://doi.org/10.1137/21M1452470): numerical differentiation with bounded noise; M2/M3 use familiar noise-amplification and indistinguishability arguments. Abstract screened.
- [Robust and universal covariance estimation from quadratic measurements](https://doi.org/10.1109/ISIT.2014.6875187): covariance sketching via rank-one measurements; query-count novelty requires direct comparison. Abstract screened.
Decision: keep the distinction between exact shared empirical risks and arbitrary bounded-error oracle. M3 is not a full-data statistical lower bound. The practical relevance of the oracle and explanation-specific novelty are unresolved.

## Ninth screen: risk reports and explanation transport
- [NIST response surface designs](https://www.itl.nist.gov/div898/handbook/pri/section3/pri336.htm): two-level designs identify main/interaction terms but not separate pure quadratics. Q1 is an explicit saturated design and classical estimability application. No query-design novelty asserted.
- [Hsu et al., ICML 2026](https://proceedings.mlr.press/v306/hsu26a.html), [arXiv:2511.21799v2 HTML](https://arxiv.org/html/2511.21799v2) Section 5.2 Theorem 5.4: loss in [0,1], covariate shift with KL(D||D')<=eps^2/8 implies f in R_D(eps/2) is in R_{D'}(eps). Target is membership with tolerance inflation. The HTML statement does not discuss PFI, attributions, or unanimous explanation claims. An appendix label-shift result likewise preserves some shared membership, not claims. V1 is compatible: exact membership transfer can reverse a unanimous group-PFI ranking. Theorem 5.4 is not a claim-transport certificate. Proof algebra not re-derived.
- [Babbar, Guo, Rudin, JMLR 2025](https://jmlr.org/papers/v26/24-0352.html): framework for explaining differences between two datasets (prototypes, feature-importance contrasts, text attributes). Section 2.6 uses the Rashomon Importance Distribution and cites robustness of those importances to dataset perturbations. Target is explaining the shift, not transporting a unanimous group-PFI ranking under membership-preserving covariate shift. Excerpt-level only; that robustness citation is not a claim-transport theorem and does not contradict V1.
- [RID, NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/1403ab1a427050538ec59c7f570aec8b-Abstract-Conference.html): data-distribution stability of reliance. Generic joint uncertainty is not a unanimous-claim certificate. V4 records the separation.
- [Quantifying Model Uncertainty with AutoML and Rashomon PDP, 2026](https://link.springer.com/article/10.1007/s10796-026-10698-3): model-multiplicity-based effect profiles; abstract screened. Generic explanation variability is established.
Decision: restricted risk-query branch remains rejected. V1 is a worst-case linear sensitivity example, not a universal necessity result. Hsu theorem audited at HTML statement level; remaining proof-level comparison pending.

## Transport audit — 2026-12-01
- [Fisher et al., JMLR 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/): switched risk explicitly averages pairs of independent observations. T11's fixed single-observation expectation interpretation is not generally valid.
- [Quantitative Stability Analysis for Distributionally Robust Optimization with Moment Constraints](https://doi.org/10.1137/15M1038529): local stability with moment constraints and second-order conditions; abstract screened, not a direct comparison of A1/A2.
- [Distributionally Robust Optimization with Moment Ambiguity Sets](https://doi.org/10.1007/s10915-022-02063-8): moment-constrained optimization baseline; abstract screened.
- Required next audit: constrained influence functions, second-order von Mises derivatives, degenerate U-statistics, and DRO local sensitivity. No claim that the A1/A2 mechanism is new. See TRANSPORT_AUDIT for corrected mathematical scope and counterexamples.

## Approximate transport screen — 2026-12-01
- [Evaluating sensitivity of distributionally robust optimization models](https://www.sciencedirect.com/science/article/pii/S0305054826002571): directional derivatives and tractable convex sensitivity subproblems for event-wise moment constraints. Important overlap with A3's moment-constrained first-order optimization; abstract screened, proof-level comparison pending.
- [Bartl et al., Sensitivity analysis of Wasserstein distributionally robust optimization problems](https://pmc.ncbi.nlm.nih.gov/articles/PMC8670962/): distributional sensitivity expansions; Wasserstein rather than our TV intersection, but local expansion is established theory.
- [Nonlinear Distributionally Robust Optimization](https://www.dcsc.tudelft.nl/~mohajerin/Publications/journal/2023/NDRO.pdf): nonlinear objectives and moment structure in DRO. Search excerpt screened, not a full theorem comparison.
- [Distributionally Robust Feature Selection](https://pmc.ncbi.nlm.nih.gov/articles/PMC13298188/): features supporting prediction across subpopulations, different target from universal PFI margin preservation.
- [Accurate and Robust Feature Importance Estimation under Distribution Shifts](https://ojs.aaai.org/index.php/AAAI/article/view/16963): robust feature-importance estimation under shift; abstract/search excerpts only.
- [The Explainability–Reliability Gap in Fraud Detection](https://www.mdpi.com/2674-1032/5/3/77): empirical SHAP/PFI stability under distribution shifts, not evidence of novelty for our mathematical target.

A3–A5 rely on standard LP duality and quadratic expansions; no new general DRO theorem claimed. A4 supplies a sharp-rate concrete PFI example. The statistical gate is whether unknown cancellation can be certified with honest and informative error bounds, beyond standard U-statistic/influence-function results. No comprehensive literature exclusion or conference readiness.

## Statistical transport screen — 2026-12-01
- [Fisher et al., JMLR 2019](https://www.jmlr.org/papers/v20/18-760.html), [full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/): U-statistic model reliance and finite-sample MCR inference. A8 builds on the same concentration ingredients; its target is simultaneous transported signed margins, not an MCR range at a single distribution. Relevant abstract/full-text excerpts checked.
- [Duchi, Glynn and Namkoong, Statistics of Robust Optimization](https://doi.org/10.1287/moor.2020.1085): inference and asymptotic coverage for robust stochastic optimization with variance expansions; abstract screened. A8 is finite-sample but uses simple union bounds, not a competing asymptotically exact method.
- [Bartl et al., sensitivity analysis of Wasserstein DRO](https://pmc.ncbi.nlm.nih.gov/articles/PMC8670962/): first-order sensitivity and constrained corrections; TV and quadratic PFI are different settings, but derivative-based robustness is not new. Abstract screened.
- [Cai, Low and Xia, adaptive confidence intervals under shape constraints](https://arxiv.org/abs/1305.5673): local modulus and honest adaptation are established statistical concepts. A7 is a direct two-point lower bound for an explicit mean family, not new adaptation theory.
No proof-level comprehensive novelty audit. Treat A6–A8 as baseline/obstruction results; do not claim the delta/sqrt(n) term or delta^-2 sample count alone is novel.

## Continuous-class transport screen — 2026-12-01
- [Fisher et al., MCR](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/), Proposition 15: covariance expression for marginal model reliance; A10/A11 directly use the established formula. No novelty in this formula.
- [Exploring and Interacting with the Set of Good Sparse GAMs, NeurIPS 2023](https://papers.nips.cc/paper_files/paper/2023/hash/b1719f44953c2e0754a016ab267fe4e7-Abstract-Conference.html): support-specific ellipsoids, importance ranges and class restrictions; publisher abstract checked. A11 assumes a single full unrestricted affine ellipsoid, not a union.
- [Robust outlier bound condition to phase retrieval with adversarial sparse outliers](https://www.sciencedirect.com/science/article/pii/S1063520325000739): rank-one lifting and global sign/phase ambiguity are classical; search excerpt checked. A9 is elementary exact interpolation, not a novel phase-retrieval result.
- [Partial Order in Chaos, JMLR 2023](https://www.jmlr.org/papers/v24/23-0149.html): consensus across a declared Rashomon class; nearest prior art for the next class-expansion question. Re-audit the full text before asserting novelty.
Decision: generic transport track suspended as primary novelty. No proof-level comprehensive exclusion of prior art.

## Model-class dependence screen — 2026-12-01
- [Fisher et al., MCR, JMLR 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/): variable importance ranges over a declared model class and conditional model reliance. B2 uses the existing conditional-switching semantics and squared-risk cancellation.
- [D'Amour et al., JMLR 2022](https://jmlr.org/beta/papers/v23/20-1335.html): underspecification and differing model behavior despite similar validation. Broad multiplicity motivation is established.
- [Laberge et al., JMLR 2023](https://www.jmlr.org/papers/v24/23-0149.html): universal local/global attribution consensus over fixed Rashomon classes. B3 concerns class expansion at equal optimum rather than a new consensus definition.
- [Hooker et al., Statistics and Computing 2021](https://link.springer.com/article/10.1007/s11222-021-10057-z): extrapolation problem for unconditional permutation and conditional importance alternatives. B2/B3 use on-distribution conditional switching, not a new importance measure.
- [CASHomon Sets, 2026](https://arxiv.org/abs/2603.15321): Rashomon sets across model classes and hyperparameters. Generic multi-class exploration is not novel.
- [Model Class Selection, Cecil project](https://sites.pitt.edu/~rmc144/projects/model-class-selection/): compares model classes by optimal predictive performance. Investigate underlying paper and inference assumptions before proposing class-completeness tests.

Publisher pages, abstracts and search excerpts screened; no full theorem-level exclusion of prior art. B1/B4 are classical Hilbert-space projections. Next gate: conditional residual tests and class-completeness guarantees, not additional geometric identities alone.

## Explanation-completeness inference screen — 2026-12-01
- [Paninski, Testing for uniformity given very sparsely-sampled discrete data](https://sites.stat.columbia.edu/liam/research/abstracts/sparse-unif-test-abs.html~): coincidence-based tests. B7's sign perturbations and collision statistic reduce to classical uniformity testing; no new sample-complexity claim.
- [Gupta and Price, COLT 2022](https://proceedings.mlr.press/v178/gupta22a.html): optimal uniformity testing rates and sharp constants; abstract checked. B7 fixed-error rate is established in the underlying problem.
- [Williamson et al., JASA 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10652709/): nonparametric variable importance and conditional-mean nuisance estimation; full-text search excerpt checked. B5 residual Gram loss is a different target, but generic conditional mean inference is established.
- [Canonne et al., Testing Conditional Independence of Discrete Distributions](https://arxiv.org/abs/1711.11560) and [Seyfried et al., COLT 2026](https://proceedings.mlr.press/v336/seyfried26a.html): discrete conditional independence testing and sample complexity. B7's restricted uniformity family does not establish general conditional independence testing rates.
Decision: generic completeness testing suspended as primary novelty. Next audit common invariant subspaces of conditional expectation operators, alternating projections and canonical correlation for uniform class design. These sources were screened at abstract/search-excerpt level, not exhaustively compared at proof level.

## Uniform completeness screen — 2026-12-01
- [Böttcher and Spitkovsky, A gentle guide to the basics of two projections theory](https://www.sciencedirect.com/science/article/pii/S0024379509005722): two orthogonal projections and canonical decomposition. B8–B9 use classical projection/cyclic-subspace mechanisms.
- [Operators which are the difference of two projections](https://www.sciencedirect.com/science/article/pii/S0022247X14005691): spectral theory for differences of projections. Ranking operators are instances.
- [A Canonical CS Representation of a Pair of Subspaces](https://epubs.siam.org/doi/10.1137/15M1009573): canonical angles and subspace geometry. No new operator theory claimed.
- [Polynomial magic III: Hermite polynomials](https://francisbach.com/hermite-polynomials/): Gaussian Hermite eigenbasis and Mehler identity; B9 derives its conditional-expectation identity directly from the generating function.
- [Convergence of the backfitting algorithm for additive models](https://www.cambridge.org/core/journals/journal-of-the-australian-mathematical-society/article/convergence-of-the-backfitting-algorithm-for-additive-models/1D9B28ECE02EC5E55859CFEB41CF78D7): alternating projections and additive-model theory already connected.
Sources screened via publisher abstracts and excerpts, not full proof-level novelty review. B8–B10 are scoped explanatory consequences of established spectral methods. Next audit dependent functional ANOVA and conditional expectation of additive functions; do not infer that finite-basis obstruction alone is new.

## Mandatory interactions screen — 2026-12-01
- [Fisher et al., MCR, JMLR 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/): conditional model reliance and model-class-dependent importance ranges are established. B12 uses conditional switching, not a new importance definition.
- [Chastaing, Gamboa and Prieur, 2012](https://arxiv.org/abs/1112.1788): generalized Hoeffding-Sobol decomposition under dependent inputs. B12–B14 use function-space membership and exact Rashomon range preservation rather than a new ANOVA decomposition.
- [Laberge et al., JMLR 2023](https://jmlr.org/papers/v24/23-0149.html): consensus across additive and other Rashomon classes. B12 asks whether consensus survives class expansion, not how to compute consensus in a declared class.
- [Exploring and Interacting with the Set of Good Sparse GAMs](https://pmc.ncbi.nlm.nih.gov/articles/PMC11018320/): sparse additive Rashomon exploration and model class reliance. B12 concerns a full unsparsified population additive space and the interaction order needed for a reference-class guarantee.
- [Exploring the cloud of feature interaction scores in a Rashomon set, ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/73b038fffc99ae11056e936f9a299508-Abstract-Conference.html): interaction-score variability across near-optimal models. Our target is necessary interaction order/dimension for exact conditional-PFI range preservation, not a new interaction score.
- [Disentangling Interactions and Dependencies in Feature Attribution](https://arxiv.org/abs/2410.23772): explicitly separates dependencies and interactions in attribution, a close thematic overlap. Abstract screened; theorem-level comparison required.
Publisher abstracts and available text excerpts screened; no comprehensive proof-level novelty review. B12–B14 combine established parity and orthonormal packing ideas; no novelty claim for those mathematical tools. Next compare law-adaptive direction discovery with noisy parity learning and sparse Fourier analysis.

## Adaptive completeness screen — 2026-12-01
- [Sason, On Data-Processing and Majorization Inequalities for f-Divergences with Applications](https://pmc.ncbi.nlm.nih.gov/articles/PMC7514244/): generalized Fano for fixed-size lists is established. B16 uses the elementary entropy version.
- [Sakai, Generalizations of Fano's Inequality for Conditional Information Measures via Majorization Theory](https://pmc.ncbi.nlm.nih.gov/articles/PMC7516745/): list decoding and information rate log(M/L); confirms the underlying tradeoff is classical.
- [Blum, Kalai and Wasserman, Noise-Tolerant Learning, the Parity Problem, and the Statistical Query Model](https://arxiv.org/abs/cs/0010022): noisy parity learning and established algorithms. B18's observation experiment is exactly LPN for a restricted candidate family; no new algorithm or unconditional hardness.
- [An improved algorithm for learning sparse parities in the presence of noise](https://www.sciencedirect.com/science/article/pii/S0304397521002516): sparse parity algorithms already studied; naive enumeration in B17 is only an information upper bound.
- [Memory-Sample Lower Bounds for Learning Parity with Noise](https://doi.org/10.4230/lipics.approx/random.2021.60): streaming memory is a different resource from output function-space dimension; no transfer of those computational bounds asserted.
- [Exploring the cloud of feature interaction scores in a Rashomon set](https://arxiv.org/abs/2305.10181) and [Partial Order in Chaos](https://jmlr.org/papers/v24/23-0149.html): explanation interactions and consensus over specified classes. B15 links range preservation to list size for arbitrary linear extensions; whether that link constitutes publishable novelty remains unverified.
These are abstract/search-excerpt screens, not comprehensive proof-level comparison. Retain the scoped reduction; move beyond parity families to structured graphical dependencies.

## Graph-structured completeness screen — 2026-12-01
- [Glauber dynamics in the presence of a magnetic field](https://new.scielo.br/j/rbef/a/g9yTsG9MTtgjFPzBK7mYJKw/?lang=en): explicitly notes that in a magnetic field two-spin evolution involves three-spin correlations. Interaction-order propagation is established in spin dynamics; B21 is not a claim to discover this phenomenon.
- [Mayer and Sollich, General solutions for multispin two-time correlation and response functions in the Glauber–Ising chain](https://doi.org/10.1088/0305-4470/37/1/002): classical correlation hierarchies and zero-field solvability. B21/B22 concern site-by-site projection words and linear-space inclusion for conditional-PFI range preservation, rather than summed-generator dynamics.
- [Nonlinear Dynamics for the Ising Model](https://link.springer.com/article/10.1007/s00220-024-05129-w): describes the standard heat-bath Glauber update, i.e. conditional resampling from neighboring spins. B19 uses the local Markov property, not new graphical-model theory.
- [Hooker et al., Unrestricted permutation forces extrapolation](https://link.springer.com/article/10.1007/s11222-021-10057-z): conditional importance avoids unrestricted extrapolation; B19–B22 retain established conditional-PFI semantics.
These sources were screened via indexed excerpts; not comprehensive theorem-level exclusion. The contribution candidate is the distinction between original-mean and recursively uniform Rashomon range requirements, with exact order and quadratic dimension separation for one known graph. Need assess usefulness of recursive uniformity and approximate, not merely exact, guarantees.

## Approximate graphical completeness screen — 2026-12-01
- [Fisher et al., JMLR 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/) and [Hooker et al., 2021](https://link.springer.com/article/10.1007/s11222-021-10057-z): established conditional switching and model-class reliance. B23/B25 use squared-loss projection geometry, not a novel importance definition.
- [Glauber dynamics in the presence of a magnetic field](https://new.scielo.br/j/rbef/a/g9yTsG9MTtgjFPzBK7mYJKw/?lang=en): established spin correlation order coupling under a field. B23 addresses scalar Rashomon range error, not new Ising expansions.
- [Lengerich et al., AISTATS 2020](https://proceedings.mlr.press/v108/lengerich20a.html): functional ANOVA purification of main and interaction effects. Different target from conditional-PFI range preservation; no claim that interaction approximation itself is novel.
- [Conditional permutation importance revisited](https://pmc.ncbi.nlm.nih.gov/articles/PMC7362659/): existing conditional importance methodology; compare inference before proposing a practical margin certificate.
Search excerpts and publisher abstracts screened; no exhaustive theorem-level comparison. B23–B25 are scoped approximation results using classical tools. Next focus on actual margin inference under approximately additive means.

## Full-reference margin screen — 2026-12-01
- [Fisher, Rudin and Dominici, JMLR 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/): conditional model reliance, prespecified model-class ranges and misspecification are already studied. B26 uses conditional difference-PFI, not a new importance definition or ratio MCR.
- [Williamson et al., JASA 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10652709/): oracle predictiveness loss on removing variables, with nonparametric inference. For squared loss B26's C is a difference of those risk-reduction quantities (unscaled); joint Q and the full-class threshold require separate comparison. B27 uses standard orthogonal-score ideas.
- [Laberge et al., JMLR 2023](https://www.jmlr.org/beta/papers/v24/23-0149.html): consensus over all models with good empirical performance. B26 gives an exact population full-L2 signed conditional-PFI minimum under a specific tolerance, rather than a new consensus definition.
Actual web search excerpts and publisher/HTML results checked; no proof-level comprehensive comparison. Next compare whether the exact tolerance threshold and its joint reduced-regression inference are already established, especially at Q=0. No novelty or efficiency claim for standard cross-fitting or orthogonality.

## Threshold identifiability audit — 2026-12-01
- [Fisher et al. JMLR 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/): HTML Section 8.2, Eq (8.2), and Section 8.2.1 directly inspected. Conditional switching, ratio CMCR, matching/weighting/imputation are established; main estimation results focus on MR. B29–B31 do not redefine conditional importance.
- [Williamson et al. JASA 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10652709/): indexed abstract/excerpt confirms efficient oracle importance inference and zero-importance testing; direct full-text access returned a challenge in this audit. B29 proves the oracle summary alone is insufficient for the threshold, not that the full methodology cannot be extended.
- [Penalized Fieller's Confidence Interval for the Ratio of Bivariate Normal Means](https://pmc.ncbi.nlm.nih.gov/articles/PMC7914261/): indexed excerpt confirms degeneracy of ordinary ratio confidence intervals near zero denominator. B30 is a bounded-threshold, sub-Gaussian conditional-PFI example, not a claim of new Fieller or Gleser–Hwang theory.
No exhaustive proof-level novelty audit. B31 uses Bernstein and existing orthogonal-score identity, not a new concentration theorem.

## Joint ranking screen — 2026-12-01
- [Laberge et al., Partial Order in Chaos, JMLR 2023](https://www.jmlr.org/papers/v24/23-0149.html): consensus partial orders are established. Search excerpt of Definition 7 confirms global relative importance consensus; B32 transitivity is not novel. B34 concerns joint realizability of linear extensions, a different target from universally true pairwise statements.
- [Fisher et al., MCR, JMLR 2019](https://www.jmlr.org/beta/papers/v20/18-760.html): established class-wide reliance ranges. B33 uses reduced-regression geometry specific to conditional squared-loss difference-PFI.
- [A Joint Confidence Region for an Overall Ranking of Populations](https://academic.oup.com/jrsssc/article/69/3/589/7058433) and [Simultaneous confidence regions for ranks](https://www.tandfonline.com/doi/full/10.1080/03610926.2025.2464084): joint statistical rank regions and simultaneous coverage are established. Distinguish uncertainty in a single population ranking from population multiplicity of rankings across near-optimal predictors.
- [Exploring and Interacting with the Set of Good Sparse GAMs](https://pmc.ncbi.nlm.nih.gov/articles/PMC11018320/): constrained model exploration using ellipsoids and convex optimization is established. Joint constraint feasibility is not a new optimization mechanism.
These citations are actual retrieved search results and excerpts in this turn, not an exhaustive full-text audit. B33/B34 reduce to classical cone distance and isotonic regression; exact insufficiency of the consensus partial order for joint ranking realizability is the scoped candidate, novelty unverified. Next screen robust ordinal regression and rank feasibility in Rashomon literature.

## Ranking representation audit — 2026-12-01
- [EXAGREE, Li et al., arXiv:2411.01956v1](https://arxiv.org/html/2411.01956v1): HTML Sections 2.2 and 3.1 directly inspected. Target-ranking optimization under a Rashomon performance budget and possible unattainability are explicit (Remark 4 refers to Appendix D). OpenReview PDF returned a browser challenge. No Appendix D proof-level audit; do not claim priority for generic rank attainability or impossibility.
- [Robust ordinal regression in preference learning and ranking, Machine Learning 2013](https://link.springer.com/article/10.1007/s10994-013-5365-4): HTML Section 4.2 directly inspected; extreme rank analysis uses joint mixed-integer comparison constraints rather than isolated pairwise comparisons. Generic joint rank queries and rank ranges are established.
- [Partial Order in Chaos, JMLR 2023](https://www.jmlr.org/papers/v24/23-0149.html): publisher abstract retrieved; partial orders for consensus are established.
B36 uses conic Caratheodory, B37 realizes a classical cardinality rule (exponential explicit conjunction list, compact alternative), B38 uses support functions and entrywise concentration. No established novelty in these mechanisms. Full-reference reduced-regression inference remains the narrower candidate; avoid claims of general ranking-feasibility novelty.

## Simultaneous norm and certification audit — 2026-12-01
- [Conflict or Ignorance in the Rashomon Set? Certified Typed Verdicts for Variable Importance](https://www.preprints.org/manuscript/202611.1456), preprint v1: inspected abstract/introduction/related work, HTML lines 71–140. Explicitly distinguishes population disagreement from sampling uncertainty; simultaneous verdicts, abstention and empirical calibration already pursued for linear coefficient and finite-class targets. Not peer-reviewed evidence of validity. Generic structural-vs-statistical certification is not sufficient novelty; compare on a common target before claiming practical superiority.
- [Fisher et al., MCR](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/): established finite-sample population Rashomon inference.
- [Empirical process lecture notes, Tibshirani](https://www.stat.berkeley.edu/~ryantibs/statlearn-s24/lectures/emp_process.pdf): search excerpt on localized empirical norm control; B39 elementary covering/Bernstein proof does not need a new localization theorem.
- [Nearly tight oblivious subspace embeddings by trace inequalities](https://dspace.mit.edu/entities/publication/653e231f-841b-4cbf-b9ca-9767f76de2da): retrieved abstract describes simultaneous norm preservation by matrix Chernoff techniques. B39 leverage assumption is classical; no rank-only relative bound claimed.
Decision: B39–B41 give a concrete rate improvement over B38 under certified rank, with classical tools and no established novelty. Prioritize falsification with learned nuisances and exact population targets; not more theory variants.

## Transition barrier screen — 2026-12-01
- [Linear Mode Connectivity in Sparse Neural Networks](https://arxiv.org/abs/2310.18769): existing sparse model interpolation and loss barrier research.
- [A Path-Based Approach to Constrained Sparse Optimization](https://epubs.siam.org/doi/full/10.1137/22M1535498): path-based sparse optimization and optimality conditions; direct full proof comparison pending.
- [Exploring and Interacting with the Set of Good Sparse GAMs](https://pmc.ncbi.nlm.nih.gov/articles/PMC11018320/): support-specific ellipsoid representation is established.
- [The Double-Edged Nature of the Rashomon Set](https://proceedings.mlr.press/v306/hsu26a.html): switching near-optimal models for reactive robustness is already motivated.
- [Practical and Efficient Rashomon Set Sampling](https://proceedings.mlr.press/v300/li26a.html): attribution-diverse model representatives are established as a sampling target.
- [Why are there many equally good models? An Anatomy of the Rashomon Effect](https://arxiv.org/abs/2601.06730): broad taxonomy of statistical, structural and procedural causes already exists.
Retrieved search results and abstract excerpts, not full theorem audit. D1 classical convex-cover connectivity and D2 exact budget–risk curve are scoped results, not priority claims. No reason to impose continuous replacement absent a concrete application.

## Selection symmetry screen — 2026-12-01
- [Nogueira et al., On the Stability of Feature Selection Algorithms](https://www.jmlr.org/beta/papers/v18/17-514.html): chance-corrected measures and inference.
- [Meinshausen and Buehlmann, Stability selection](https://rss.onlinelibrary.wiley.com/doi/10.1111/j.1467-9868.2010.00740.x): search excerpt explicitly connects feature-order-independent procedures with exchangeability of selected noise variables.
- [Quantifying uncertainty and stability among highly correlated predictors](https://arxiv.org/abs/2505.06760): correlated-feature subspace stability.
- [Reproducibility in Learning](https://arxiv.org/abs/2201.08430), [List and Certificate Complexities in Replicable Learning](https://proceedings.neurips.cc/paper_files/paper/2023/hash/61d0a96d4a73b626367310b3ad32579d-Abstract-Conference.html), [On the Structure of Replicable Hypothesis Testers](https://arxiv.org/abs/2507.02842): established reproducibility with shared randomness, list/certificate variants, and symmetry in testing. Independent-run support agreement is different.
Actual search results/abstracts checked; no proof-level exclusion. E1–E4 use elementary invariance and TV arguments. Do not claim generic stability or replicability novelty.

## Controlled symmetry audit — 2026-12-01
- [Stability selection, 2010](https://onlinelibrary.wiley.com/doi/10.1111/j.1467-9868.2010.00740.x/full): retrieved excerpt explicitly states order independence with exchangeable distributions.
- [Stability selection via variable decorrelation, 2026](https://link.springer.com/article/10.1007/s11222-026-10916-7): retrieved excerpt explicitly demonstrates order sensitivity and discusses correlated equally relevant predictors.
- [On the Stability of Feature Selection Algorithms, 2018](https://www.jmlr.org/beta/papers/v18/17-514.html), [A Stability Measure for Correlated Features, 2019](https://ecmlpkdd-storage.s3.eu-central-1.amazonaws.com/former-websites/2019/downloads/paper/211.pdf), [An Importance Weighted Feature Selection Stability Measure, 2021](https://jmlr2020.csail.mit.edu/papers/v22/20-366.html): existing chance-corrected and correlated-feature metrics.
Actual search excerpts, not full proof comparison. E5 and the locked simulation are useful controls but do not establish novelty beyond known order dependence. No broad algorithm claim.

## Classification loss audit — 2026-12-01
- [Fisher et al. JMLR 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/): HTML Section 3 (difference reliance), Section 8.2 (conditional switching), Section 5 assumptions 1–3 (bounded loss) directly inspected. Unrestricted logit pathology does not refute their results.
- [xplainfi, R Journal 2026](https://journal.r-project.org/articles/RJ-2026-054/): lines 53–60 directly inspected; conditional PFI preserves predictor dependence structure. [CPI documentation](https://search.r-project.org/CRAN/refmans/cpi/html/cpi.html) search result explicitly supports log-loss.
- [Hooker et al., Unrestricted Permutation forces Extrapolation](https://arxiv.org/abs/1905.03151): retrieved abstract concerns input extrapolation. F1/F2 have full input support and independent inputs in the example, but label-overlap can fail.
No full proof-level novelty exclusion; unbounded loss/density-ratio arguments are classical. No priority or venue claim.

## Log-loss stability audit — 2026-12-01
- Reid and Williamson, [Information, Divergence and Risk for Binary Experiments](https://jmlr.org/beta/papers/v12/reid11a.html) and [Composite Binary Losses](https://www.jmlr.org/beta/papers/v11/reid10a.html): retrieved publisher abstracts and indexed excerpts establish proper-loss regret, Bregman divergence and variational representation.
- [Bregman Divergence Bounds and Universality Properties of the Logarithmic Loss](https://arxiv.org/abs/1810.07014): retrieved abstract establishes related regret comparisons.
- [Conditional permutation importance revisited](https://pmc.ncbi.nlm.nih.gov/articles/PMC7362659/) and [Conditional variable importance for random forests](https://pmc.ncbi.nlm.nih.gov/articles/PMC2491635/): established conditional permutation methods.
No full proof-level comparison this turn. F3–F5 specialize classical convex duality, recession and local curvature to PFI; fixed-law counterexample is not proof of novelty.

## Clipping and calibration — 2026-12-01
- [Bach, Self-concordant analysis for logistic regression](https://arxiv.org/abs/0910.4627), [Adaptivity of Averaged SGD to Local Strong Convexity](https://jmlr.org/beta/papers/v15/bach14a.html): retrieved abstracts; established generalized logistic curvature analysis, used in F6.
- [Classifier calibration: a survey](https://doi.org/10.1007/s10994-023-06336-7): indexed excerpt on proper scoring rules and probability calibration. F8 uses the population conditional-expectation identity, not empirical calibration metrics.
- [Conditional permutation importance revisited](https://pmc.ncbi.nlm.nih.gov/articles/PMC7362659/): retrieved indexed excerpt on conditional permutation.
No full proof-level exclusion. F6–F8 are scoped derivations using established tools; no priority claim. Suspend standalone loss-semantics direction.

## Decision multiplicity audit — 2026-12-01
- [Jain et al., Allocation Multiplicity, FAccT 2025](https://arxiv.org/html/2503.16621v2): directly inspected Sections 3.1–3.3, especially lines 121–152; predictive risk tolerance versus allocation utility tolerance explicitly distinguished; Proposition 3.8 addresses combinatorial allocation counts. G1–G2 instead quantify the minimum inducing-risk cost and worst-case utility distortion at complete recovery, not the distinction itself.
- [Haghighat et al., Resolving Predictive Multiplicity, 2026](https://arxiv.org/html/2601.09071v1): introduction and related work lines 49–86 directly inspected; held-out local corrections, pairwise reconciliation and distillation already studied.
- [Bonasera and Pisinger, Largest Rashomon sets of decision trees for robust contextual optimization](https://arxiv.org/abs/2610.04385), preprint dated 2026-10-03: full-text introduction/related work lines 18–54 directly inspected; JERO-derived joint decision and maximal risk radius, tree-neighborhood constraints. HTML-specific URL failed; rendered abs-page full text accessible. Generic robust radius optimization not new.
- [Liu and Grigas, Risk Bounds and Calibration for a Smart Predict-then-Optimize Method, NeurIPS 2021](https://arxiv.org/abs/2108.08887): retrieved abstract on surrogate-to-decision regret calibration, not full proof audit.
G1–G2 elementary projection/norm geometry and a scoped lower construction. No proof-level novelty exclusion of exact complete-recovery distortion. No real use case requiring score-based allocation instead of direct utility optimization established; no new standalone flagship.

## Explanation evaluation semantics — 2026-12-01
- [Metamorphic Testing with the Rashomon Set](https://arxiv.org/abs/2606.06056), 2026-06-04: directly inspected rendered full text Sections III-A/B/C and IV-A (lines 37–73); MR1–MR5 compare attribution and additive perturbation behavior; inputs standardized; authors explicitly qualify violation interpretation. H1–H2 show exact SHAP can violate the relations without computation error even after standardization. No critique of sensitivity as a separately defined target.
- [An Anatomy of the Rashomon Effect](https://arxiv.org/html/2601.06730v1): inspected Sections 1–2; taxonomy and multiplicity definitions already established.
- [Impossibility Theorems for Feature Attribution](https://pmc.ncbi.nlm.nih.gov/articles/PMC10786278/), [Attribution-based Explanations that Provide Recourse Cannot be Robust](https://jmlr.org/papers/v24/23-0042.html), [Local Additive Feature Attribution: A Mathematical Taxonomy and Reporting Checklist](https://arxiv.org/abs/2607.14271), and [Do Feature Attribution Methods Correctly Attribute Features?](https://cdn.aaai.org/ojs/21196/21196-13-25209-1-2-20220628.pdf): retrieved abstracts or search excerpts only; distinction between attribution semantics and behavior probes is established. PDF not directly inspected.
H1–H3 are specific diagnostic examples using elementary linear Shapley identities and Gaussian probability. No exhaustive proof-level novelty exclusion.

## Metric inversion follow-up — 2026-12-01
- [Spieker et al.](https://arxiv.org/abs/2606.06056): rechecked rendered full text Section III-B, lines 46–48, MR1 definition; H4 is specific to FS and FS_rank, not AOPC or all MR metrics.
- [Yeh et al., On the (In)fidelity and Sensitivity for Explanations](https://arxiv.org/abs/1901.09392): directly opened abstract/introduction, existing analysis of metric-optimal explanations and perturbation-dependent evaluation.
- [Tomsett et al., Sanity Checks for Saliency Metrics](https://arxiv.org/abs/1912.01451): retrieved search/abstract evidence on metric reliability and differing rankings.
The deliberately incorrect-SHAP control establishes an explicit metric inversion with efficiency retained, but not a new general metric-gaming problem. No full proof-level novelty exclusion or replication of original datasets.

## Sampling adequacy audit — 2026-12-01
- [Li, Barnard and Deng, Practical and Efficient Rashomon Set Sampling for Model Interpretability, AISTATS 2026](https://proceedings.mlr.press/v300/li26a.html): publisher abstract directly retrieved, lines 12–16. Efficient attribution-diverse sampling, SER and FER already studied. Linked PDF retrieval failed (unsupported content type); exact FER definition and algorithm not inspected. I2 concerns generic marginal ranges, not a verified failure of FER or their sampler.
- [Exploring the Whole Rashomon Set of Sparse Decision Trees](https://pmc.ncbi.nlm.nih.gov/articles/PMC10544768/): indexed excerpt discusses sample estimates of MCR when enumeration impractical.
- [Allocation Multiplicity](https://doi.org/10.1145/3715275.3732138): indexed excerpt notes unrepresentative recovered allocations.
- [Worst-Case Violation of Sampled Convex Programs](https://optimization-online.org/wp-content/uploads/2010/01/2525.pdf), [Best and random approximation of a convex body by a polytope](https://www.sciencedirect.com/science/article/am/pii/S0885064X22000176): indexed excerpts only; established probability-vs-worst-case and polytope approximation distinctions. No PDF or proof-level audit.
I1 is classical spherical-cap probability specialized to PFI; I2 is a concrete joint-vs-marginal diagnostic. No priority claim or replication.

## GRS representation audit — 2026-12-01
- [Li et al., AISTATS 2026](https://proceedings.mlr.press/v300/li26a.html), [cached full-text PDF excerpt](https://openreview.net/pdf?id=s5uWSekRR9#page=3): retrieved lines 312–557, Eq. 7–14 and Algorithm 1. FER is the sum of attribution spans; masked reference family is explicitly a subset (Prop. 4.1). I4 proves a scoped zero-noise representation gap for singleton marginal PFI with an optimal reference. Not a refutation of their subset or convergence claim. Direct PDF and screenshot access blocked by browser challenge; original GitHub implementation not located via repository searches, no code replication or original-data results. Supersedes the previous uncertainty about FER's definition, not the previous limitation on implementation access.

## Public GRS component — 2026-12-01
- [Author repository](https://github.com/Sichao-Li/generalized_rashomon_set), [PyPI v0.2.0](https://pypi.org/project/generalized-rashomon-set/0.2.0/): author source and Oct 20, 2026 release located. PyPI provenance commit 27eda13183e44a5cc0179c887746c47c934b14a8. Pinned _search.py, _feature_space.py, _attribution.py, _explainer.py inspected. Original _search.py blob verified and core greedy_mask_search executed locally with adapters. Full package download/install failed. This version samples single masks and also has a distinct joint-mask interaction stage; do not conflate it with the complete AISTATS algorithm.
- [Fisher et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/) and [Laberge et al.](https://www.jmlr.org/papers/volume24/23-0149/23-0149.pdf#page=18): indexed excerpts confirm established constrained model-reliance and trust-region optimization. No fresh PDF proof audit. I5 uses classical ellipsoid geometry and demonstrates a target-specific limitation of single-mask sampling, not a new optimizer.

## Nonlinear FISC representation audit — 2026-12-01
- [Li et al., ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/file/73b038fffc99ae11056e936f9a299508-Paper-Conference.pdf): directly inspected rendered PDF pages 3 and 5, Eq. (1)–(4), Eq. (9), Fig. 2. Same polynomial x_i+x_j+x_i*x_j appears in Fig. 2. Eq. (3) uses a single model for all effects, Eq. (9) mixes joint and single masked models; public v0.2.0 implements Eq. (3). I8–I9 audit that same-model score. The risk-matching claim in Section 2.1 does not imply explanation matching; our counterexample actually matches risk. No claim of refuting the original risk equivalence or all preprocessing families.
- [Multimodal Learning with Rashomon Analysis for Battery Discharge Capacity Prediction](https://doi.org/10.1002/aidi.70140): retrieved indexed excerpt, Section 4.2.1 uses mask-based local exploration as one stage alongside a broader model subset. This is evidence of an applied use of GRS, not evidence of a failure in that study. No actual data, source reproduction or pipeline audit.
Mechanism is elementary polynomial coefficient tying and orthogonal risk geometry. Full proof-level novelty exclusion and practical benefit not established.

## Frozen convex output adapters — 2026-12-01
- [Ning et al., Linear Models Based on Noisy Data and the Frisch Scheme, SIAM Review 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4856315/): retrieved indexed excerpts identify minimum-rank PSD diagonal completion (Shapiro minimum rank) and negative off-diagonal Gram matrices. Direct PMC opening blocked by browser challenge; no complete proof audit. I10 reduces convex mask evaluation count exactly to this established problem.
- [Achieving interpretable machine learning by functional decomposition of black-box models into explainable predictor effects](https://www.nature.com/articles/s44387-025-00033-7), [Meta-ANOVA](https://link.springer.com/article/10.1007/s42952-024-00302-2): retrieved indexed excerpts; fixed-model functional decomposition is established.
- [Public GRS package](https://pypi.org/project/generalized-rashomon-set/), [AISTATS 2026](https://proceedings.mlr.press/v300/li26a.html): retrieved package description and abstract. No claim that their implementation uses convex mixtures or that the adapter is a replacement for their intended sampler.
I10–I11 specialize existing covariance/moment geometry; no priority claim or empirical frozen-model use case.

## Direct completeness consolidation comparison — 2026-12-01
- [Laberge et al., JMLR 2023](https://jmlr.org/papers/volume24/23-0149/23-0149.pdf): PDF images pp.17 and 41 (zero-based 16 and 40) inspected; Eq.26–27 and Eq.54–57 establish linear contrast extrema over a fixed additive/kernel ellipsoid. Section 7.2.2 text acknowledges approximate ensemble diversity underestimation. No novelty in fixed-class optimization or generic query-directed witnesses.
- [Hooker et al., Statistics and Computing 2021](https://link.springer.com/article/10.1007/s11222-021-10057-z): directly retrieved Section 4, Theorems 2–3, lines 273–317, existing conditional replacement/reduced regression targets. Keep exact signed difference-PFI normalization; do not equate LOCO and PFI scales.
- [Fisher et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/) and [Sparse GAM Rashomon](https://pmc.ncbi.nlm.nih.gov/articles/PMC11018320/): retrieved indexed excerpts confirm prior class-relative importance ranges.
Narrow retained question is original-mean class adequacy relative to a declared larger reference under common absolute risk cap. B1–B25 are classical projection/conditional-expectation mechanisms with scoped constructions; no proof-level priority exclusion.

## Direction learning — 2026-12-01
- [Multiple-Splitting Projection Test for High-Dimensional Mean Vectors, JMLR 2022](https://jmlr.org/papers/v23/20-1103.html), [Projection Test for Mean Vector in High Dimensions, JASA 2024](https://doi.org/10.1080/01621459.2022.2142592), [Cross Projection Test for High-Dimension Mean Vectors](https://www3.stat.sinica.edu.tw/statistica/J35n2/J35N222/J35N222.html): retrieved abstracts/indexed excerpts establish projection learning, split inference and mitigation of split power loss. No full proof audit. v4.6 reduces known-design directional leakage to standard Gaussian mean testing; invariant norm comparator is classical, no novelty.

## Summary identification — 2026-12-01
- [NIST partial correlation](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/partcorr.htm): retrieved formula for three-variable partial correlation; the PSD interval in K1 is classical.
- [Fisher et al., MCR, JMLR 2019](https://www.jmlr.org/beta/papers/v20/18-760.html) and [Hooker et al., conditional permutation](https://link.springer.com/article/10.1007/s11222-021-10057-z): retrieved abstracts/excerpts, existing model reliance and conditional replacement targets. K1–K3 extend repository B29 endpoint example and B26 paired-score expression; no complete proof-level novelty comparison or actual federated information constraint.

## CASHomon signed-score audit — 2026-12-01
- [Ewald et al., CASHomon](https://arxiv.org/html/2603.15321v1), directly inspected Sections 3, 5.3, 6, Appendix 0.E.3; ECML-PKDD 2026 listing. Multi-class importance variability is established. Different reference risks explicitly acknowledged. Marginal PFI, RMSE/Brier, not our conditional squared-risk target. [Author source](https://github.com/slds-lmu/paper_2024_rashomon_set/tree/ca92ace4f151ba3d06df6732af0f0d22536b5595): unguarded divide-by-maximum in applications/vic.R and vic_TreeFARMS.R; signed edge case verified with constructed populations, actual plotted-model impact unknown. See CASHOMON_NORMALIZATION_AUDIT.
- [Donnelly et al., UNIVERSE, AISTATS 2026](https://proceedings.mlr.press/v300/donnelly26a.html): publisher abstract directly inspected; missing-feature importance bounds and credit risk application already studied. No full theorem audit.


## Explanation-law consistency screen — 2026-12-03
Donnelly et al., NeurIPS 2023 RID, https://proceedings.neurips.cc/paper_files/paper/2023/file/1403ab1a427050538ec59c7f570aec8b-Paper-Conference.pdf, Section 3.1 Eq. (2), printed p.5 directly inspected by page rendering: averages fractions of acceptable models with importance below threshold across datasets; continuous-class fractions depend on a chosen volume measure. Model class is fixed in this estimand; M1 examines cross-class comparison, not a contradiction of its fixed-class theory. Li et al., AISTATS 2026, https://proceedings.mlr.press/v300/li26a.html, proceedings abstract inspected: attribution-diverse compact sampling and range coverage, distinct from preserving probability laws. Perlman and Wellner, Symmetry 2011, https://doi.org/10.3390/sym3030574, Section 2 Propositions 2.1–2.2 directly read: radial/sphere decomposition, Beta coordinate-square law, impossibility of uniform one-dimensional marginal on a rotationally invariant unit ball of dimension >=4. This directly overlaps M1 d=1 feasibility/moment argument; M1 general-d finite TV optimization and PFI witness are scoped derivations, priority unverified. No comprehensive literature claim; search focused on projective consistency and spherical marginals.


## Score-family consensus screen (2026-12-03)
Ehm et al. (2016), https://academic.oup.com/jrsssb/article-abstract/78/3/505/7040984 : abstract/indexed excerpts establish elementary-score mixtures and Murphy diagrams, including binary probabilities. Strong overlap with SL1; full proof not inspected. Triptych https://doi.org/10.1016/j.ijforecast.2023.09.007 indexed excerpt establishes elementary-score reconstruction; direct DOI access failed. Laberge et al. https://www.jmlr.org/beta/papers/v24/23-0149.html abstract directly inspected: universal feature-order consensus over Rashomon sets already studied. https://scikit-learn.org/stable/modules/permutation_importance section 5.2 directly inspected: marginal PFI ranking dependence on score already acknowledged. B2 and F3–F6 address fixed-score squared/log-loss geometry; SL2 varies explanation score under fixed reference risk, not separately scaled risk sets. Initial focused search, no proof-level priority claim. Need substantive constraint/gap beyond classical score dominance and subset optimization; otherwise reject.


## Task-uniform coherence screen — 2026-12-03
Perlman and Wellner (2011), https://www.mdpi.com/2073-8994/3/3/574, directly inspected Sections 2–3 including Eq. (3) (semicircle marginal of uniform disk) and Propositions 2.1–2.2. M2 requires uniformity of both larger joint ball and smaller projected ball, not rotation symmetry of a compromise law. TV data processing is standard; https://doi.org/10.1093/imaiai/iaab021 indexed text explicitly states it; full article inaccessible. RID NeurIPS abstract retrieved https://proceedings.neurips.cc/paper_files/paper/2023/hash/1403ab1a427050538ec59c7f570aec8b-Abstract-Conference.html; detailed definition from M1 record, not freshly verified (PMC challenge/arXiv HTML unavailable). Classical reduction, no priority claim or exhaustive coupling literature audit.


## Learning-curve information screen (2026-12-03)
Dive into Deep Learning, https://d2l.ai/chapter_mdl-optimization/mdl-gradient-based-optimization.html, Section 35.1.2.2, Eq. 35.1.9 and 35.1.10 directly inspected: per-mode quadratic GD contraction and equal absolute extremal contraction at the optimal fixed step are classical. Individual Arbitrariness and Group Fairness (NeurIPS 2023), https://proceedings.neurips.cc/paper_files/paper/2023/hash/d891d240b5784656a0356bf4b00f5cdd-Abstract.html, abstract/indexed Definition 1 excerpt: randomized training already defines empirical Rashomon models. Apicella et al. https://arxiv.org/abs/2609.32934 abstract: stochasticity and multiple types of multiplicity are already studied. Neither full paper inspected this turn. M4 specializes exact quadratic dynamics to a conditional explanation-identification bound; no proof-level novelty comparison. No claim of a new optimization algorithm.

# Theory — consolidated living record, 2026-12-01

This file holds the definitions and retained baseline and negative results T1--T15, with corrections from TRANSPORT_AUDIT.md. Topic notes under research/ remain as archived detail; they are not duplicated here. See NORTH_STAR.md for the conjecture history and PAPER_SKETCH.md for the honest submission assessment.

## Problem
Fix a model class F, loss L_P(f)=E_P ell(f(X),Y), attainable optimum L*, additive tolerance eps >= 0, and a declared explanation functional phi:F -> R^k. R_eps={f:L_P(f)-L*<=eps}. E_eps=phi(R_eps). Distinguish the empirical set (replace P by sample) from the population set. A statement C is supported at tolerance eps iff E_eps subset C. A causal interpretation requires additional structural assumptions; this is predictive explanation analysis.

## T1 [CLASSICAL baseline] Exact linear contrast width
Let f_beta(x)=x^T beta, squared risk, finite second moments, Sigma=E[XX^T], beta* any least-squares minimizer, beta unrestricted. Normal equations give L(beta)-L*=d^T Sigma d, d=beta-beta*. For c^T beta:
- if c in range(Sigma), the exact range is c^T beta* +/- sqrt(eps c^T Sigma^+ c);
- otherwise the range is R even at eps=0.
Proof: diagonalize Sigma; Cauchy-Schwarz in positive eigenspace gives the upper bound, attained by d=+/- sqrt(eps) Sigma^+ c / sqrt(c^T Sigma^+ c) for nonzero c in range. For a null direction v with c^T v != 0, beta*+tv has unchanged risk for all t. c=0 is trivial.
This is classical estimability/ellipsoid geometry, not a contribution. With coefficient constraints, sparsity or regularization the formula need not hold; a penalty can break ties without observational information.

## T2 [DERIVED illustration] Dependence controls explanation width, not just predictive fit
Standardized two-feature covariance [[1,rho],[rho,1]], |rho|<1. Contrast c=(1,-1) has full width 2 sqrt(2 eps/(1-rho)); c=(1,1) has full width 2 sqrt(2 eps/(1+rho)). At rho=1, the difference is unidentifiable but the sum has width 2 sqrt(eps). Individual coefficients are unbounded at rho=1. For beta*=(1,1), rho=1, beta=(2,0) and (0,2) predict identically. A consensus obtained by symmetric regularization is a selection rule, not evidence that the true coefficients are equal.

## T3 [DERIVED illustration] Marginal ranges cannot recover joint claims
With center zero, consider feasible explanation sets {(t,t): |t|<=1} and {(t,-t): |t|<=1}. Both marginal ranges equal [-1,1], yet the claim phi_1=phi_2 holds universally only in the first set. Even the full joint set is conditional on F, P, ell, eps, phi; exact joint exploration/partial order already has related prior art.

## T4 [DERIVED baseline] Claim-specific risk gap
For a scalar score g(f) (positive means claim holds), define Delta=inf_{f:g(f)<=0}(L_P(f)-L*) with inf empty=+infinity. If Delta>eps, every f in R_eps has g(f)>0. If Delta<eps, there exists a violating model. At equality, violation depends on attainment. Compactness/continuity or explicit attainment resolves this boundary. This is constrained risk optimization, not novelty.
If sup_f |L_n(f)-L_P(f)|<=eta, then for any fixed F and eps: R_P(eps) subset R_n(eps+2eta) and R_n(eps) subset R_P(eps+2eta). Proof: both the loss and the infimum change by <=eta. The empirical and population claim gaps differ by <=2eta when the violating class is nonempty and g is fixed. A data-adaptive g requires additional uniform control. This does not establish a useful finite-sample rate.

## T5 [CLASSICAL baseline] Additional information in a known linear model
With fixed positive-definite information M, one observation direction x adds xx^T. Sherman-Morrison gives the reduction in c^T M^-1 c as (c^T M^-1 x)^2/(1+x^T M^-1 x). Under fixed ellipsoid radius and common noise assumptions this reduces contrast width. With singular M, estimability requires c in the range of updated M. This is classical c-optimal design, not novelty. Risk reweighting or new data can change the optimum and tolerance; Rashomon sets are not automatically nested. Valid acquisition needs declared support, costs, noise and invariant model assumptions.

## T6 [DERIVED] Claim transport under covariate shift
V1 proves exact membership transfer and identical candidate loss laws need not imply unanimous group-PFI ranking transfer. For bounded switched loss a sufficient worst-case margin is O(delta) under TV<=delta. V1 exhibits order-sharp linear sensitivity, not necessity for every class or source. No general reverse implication, group-marginal-only bound, or conditional-PFI fragility ordering is asserted.

## T7 [DERIVED, scoped] Worst-case linear sensitivity survives exact loss preservation
In V1, p=1/4+/-h, TV=2h and group-PFI contrast changes by 4h=2 TV while the full finite-class loss law agrees. This rules out a uniform o(delta) guarantee over all such problems, not improvement for particular classes or source laws. A1 below demonstrates a contrasting quadratic regime.

## T8 [DERIVED, scoped] One-parameter V1 moment constraint
In V1 the contrast depends linearly on p=E[C^2]. Fixing p freezes it; allowing the V1 shifts permits linear variation. This dichotomy is specific to that family.

## T9 [CLASSICAL baseline] Moment-constrained expectation modulus
For a fixed bounded integrand g and laws P,Q agreeing on expectations of v in a linear subspace V, with TV<=delta:
|E_P g-E_Q g|<=2 delta inf_{v in V} ||g-v||_infty.
Proof: subtract the matched expectation E_P v-E_Q v and apply the TV bound. Not a formula for general nonlinear population functionals.

## T10 [CORRECTED] Likelihood-ratio bounds imply TV, not equivalence
If 1/Gamma<=dQ/dP<=Gamma, TV<=(Gamma-1)/(Gamma+1). Replacing the ratio constraint by this TV bound is a relaxation. Joint moment and ratio constraints can be strictly stronger than either alone; see three-atom counterexample in TRANSPORT_AUDIT. Former collapse claim rejected.

## T11 [CORRECTED] PFI is a quadratic law functional
Marginal switched risk is E_{P x P} k_f with fixed kernel, not generally E_P of a fixed single-observation function. Difference PFI subtracts original risk; a group contrast cancels original risk. A fixed-membership minimum is Lipschitz in the maximum component change, not in general equal to the same IPM. First-order cancellation is possible under risk constraints. See A1/A2.

## T12 [DERIVED, scoped] Full unrestricted linear risk identifies PFI
If all linear coefficient vectors have identical squared risk under P and Q, then the quadratic risk coefficients c,b,Sigma coincide. With centered inputs and outcome (or fixed equal means), marginal PFI is determined by these moments; hence no separation of this kind in that centered unrestricted class. Without centering, risk moments alone need not determine covariance-based PFI; A9/A10 settle the stronger full joint loss-law case: global sign ambiguity can change means and PFI even for the full homogeneous linear class. The finite-class V1 result is unaffected.

## T13 [DERIVED, scoped] Loss-law nonidentifiability
A finite loss-vector law need not determine a population-dependent explanation functional. V1/J1 exhibit this. The observation is consistent with classical sufficiency and IPM bounds; novelty not established.

## T14 [REJECTED as universal claim] Smoothness does not imply linear sensitivity
A1 gives a fixed source and finite nontrivial Rashomon class with exact joint loss-law preservation and sharp quadratic unanimous PFI margin variation. The earlier universal linear-order claim and the associated closure inference are false. Classical second-order sensitivity may explain the result; novelty unverified.

## T15 [CORRECTED] Risk-boundary entry
For bounded loss, uniform risk change <=B TV implies excess-risk change <=2B TV by comparing infima. Membership changes require proximity to the tolerance boundary; this does not determine the entering branch's explanation, nor preclude higher-order variation inside unchanged membership. No general nonconvex impossibility established.

## A1/A2 [DERIVED; novelty unverified]
See [TRANSPORT_AUDIT](TRANSPORT_AUDIT.md) for an exact quadratic modulus 8 delta^2 under loss-law preservation, linear variation under membership preservation alone, and the finite-support local projected derivative criterion. No submission-ready theorem or empirical benchmark claimed.

## A3–A5 [DERIVED; novelty unverified]
See [APPROXIMATE_TRANSPORT](APPROXIMATE_TRANSPORT.md). Approximate risk preservation yields a first-order LP support function with a quadratic remainder. At a first-order-degenerate source, the upper modulus is O(min(delta,r)+delta^2); a unique active model with nonconstant gradient and nonzero constrained quadratic form gives a matching local absolute rate. A1 realizes the rate for absolute change and one-sided margin degradation. Tied active models require the minimum of their quadratic forms; nonzero curvature of one model alone does not ensure nonzero margin sensitivity.

## A6–A8 [DERIVED; novelty unverified]
See [STATISTICAL_TRANSPORT](STATISTICAL_TRANSPORT.md). In a specified full-data PFI family, exact risk-preserving degradation is R(t,delta)=8|t|delta+8delta^2. Honest uniform upper certificates pay Omega(delta/sqrt(n)) at the degenerate source t=0; matching fixed-confidence adaptation to the quadratic scale needs n=Theta(delta^-2). This is ordinary mean estimation and two-point testing, not new minimax machinery. A8 supplies a conservative simultaneous finite-class U-statistic/LP certificate for known finite support and conditional mechanism; margin and membership estimation can dominate the derivative error.

## A9–A11 [DERIVED; novelty unverified]
See [CONTINUOUS_TRANSPORT](CONTINUOUS_TRANSPORT.md). Full homogeneous squared-loss joint laws identify only the centrally symmetrized observation law, whereas full affine loss laws identify the data law. A10 gives full homogeneous-class unanimous PFI reversal with common stochastic conditional mechanism and positive tolerance shrinking with shift squared. A11 shows equality of one full-rank affine Rashomon ellipsoid at known positive tolerance identifies all difference-PFI maps and ranges; classical geometry and covariance formulas.

## B1–B4 [DERIVED; novelty unverified]
See [CLASS_DEPENDENCE](CLASS_DEPENDENCE.md). Nested closed linear function classes under squared risk have an exact separation of optimal-risk gain and added explanation directions for bounded linear contrasts. Conditional difference-PFI is linear in the predictor (conditional switching preserves the input distribution). B3 constructs an ordinary linear versus expanded additive class with the same unique Bayes optimum, full support and different unanimous ranking status at the same positive tolerance. B4 characterizes explanation completeness of Bayes-containing classes by inclusion of the relevant Riesz representers. These are classical projection mechanisms plus a concrete PFI example.

## B5–B7 [DERIVED; novelty unverified]
See [COMPLETENESS_INFERENCE](COMPLETENESS_INFERENCE.md). Missing representer Gram energy controls the exact Hausdorff gap between joint explanation ellipsoids. An explicit categorical conditional-PFI family has a common known Bayes predictor and identical small-class risks but different completeness and ranking-transfer status. Testing the null against separated alternatives needs Theta(sqrt(K)/a^2) iid observations, with a collision-statistic upper bound and matching mixture lower bound. This is a direct realization of classical uniformity testing, not new minimax theory.

## B8–B10 [DERIVED; novelty unverified]
See [UNIFORM_COMPLETENESS](UNIFORM_COMPLETENESS.md). Uniform completeness across every regression mean in a class requires invariance under the individual conditional expectation operators or their differences for signed ranking contrasts. These are distinct: ranking completeness can be strictly weaker. A single Gaussian nonlinear seed with infinitely many Hermite modes requires an infinite-dimensional exact invariant extension, even for ranking alone. A finite Gaussian tail construction preserves the original seed exactly and gives leakage at most rho^(N+1) in dimension 2N+2. For a single self-adjoint contraction, spectral binning gives dimension <=dL and leakage <=1/L from a d-dimensional seed. Classical operator geometry, not established novelty.

## B11–B14 [DERIVED; novelty unverified]
See [MANDATORY_INTERACTIONS](MANDATORY_INTERACTIONS.md). For full hierarchical function spaces generated by proper-coordinate functions, ranking invariance and individual conditional-PFI invariance coincide. A full-support binary parity distribution with independent proper marginals and Bayes mean x_1 requires interaction order d-1 to preserve signed conditional-PFI ranges; degree <=d-2 has a strictly positive exact half-width deficit and may falsely certify ranking consensus relative to full L2. Known-law additive-seed invariant closure has dimension 2d+1, but a single common linear class across parity laws with identical pairwise marginals requires dimension 2^d-1 for exact completeness. Approximate universal dimension is at least d+1+(2^d-d-2) max(0,1-eta/C), where C=sqrt(eps) rho^2(1-rho)/sqrt(1-rho^2) and eta is scalar half-width error. These bounds are for a fixed law-independent class, not a law-adaptive predictor or arbitrary nonlinear architecture.

## B15–B18 [DERIVED; novelty unverified]
See [ADAPTIVE_COMPLETENESS](ADAPTIVE_COMPLETENESS.md). For a known univariate Bayes mean and M possible parity dependency laws, an arbitrary adaptive linear extension of the additive class by q dimensions that achieves scalar half-width deficit <=eta<C must cover the true parity in a list of size at most floor(q/(1-eta/C)). Classical list Fano gives a sample-dimension lower bound, matched in order by top-q empirical parity scores: Theta(log(M/q)/rho^2) for fixed confidence, rho<=1/2, eta<=C/2, q<=M/8. This is a scoped information-theoretic result, not a computational hardness theorem or uniform closure over expanded means.

## B19–B22 [DERIVED; novelty unverified]
See [GRAPH_COMPLETENESS](GRAPH_COMPLETENESS.md). For binary graphical models, the minimal linear extension preserving conditional-PFI ranking ranges for all ORIGINAL additive Bayes means is V1+span{E[X_j|X_-j]}, dimension <=2d+1 and interaction order bounded by maximum graph degree (or 1). On a positive-field nearest-neighbor Ising path, original-mean completion has exact dimension 2d-1 and degree 2. Requiring completeness for EVERY mean in the expanded class instead forces a degree-(d-1) function even for rankings alone, by individual conditional-projection words that omit a coordinate at each step. Distinct forward/reverse leading monomials over intervals yield dim W>=d+1+(d-2)^2. This is a known-law quadratic dimension lower bound, not an exponential lower bound or exact closure dimension. Zero-field paths have invariant additive class. High-degree coefficients may be exponentially small.

## B23–B25 [DERIVED; novelty unverified]
See [APPROXIMATE_GRAPH](APPROXIMATE_GRAPH.md). On a positive-field Ising path, the worst scalar conditional-PFI ranking half-width deficit of the additive class over unit-norm original additive Bayes means is Theta(sqrt(eps) J^4) as coupling J tends to zero, uniformly in dimension d>=3. Exact interaction order therefore does not measure practical approximation loss. A three-spin path tensored with independent spectator variables gives constant deficit for V_k over changing unit means in V_k, even as k grows: degree truncation alone is not a uniform approximation principle. A learned conditional-mean augmentation gives a quadratic approximation-gap bound when the relevant representer norm is bounded below; known finite blankets admit elementary cellwise concentration. This is not an n^-1 confidence interval for the population importance or margin.

## B26–B28 [DERIVED; novelty unverified]
See [FULL_REFERENCE_MARGIN](FULL_REFERENCE_MARGIN.md). For squared loss and conditional difference-PFI, the exact full-L2 Bayes-relative ranking minimum is 2(C-sqrt(eps Q)), with C=||u||^2-||v||^2, Q=||u-v||^2 and u=E[Y|X_-k], v=E[Y|X_-j]. The threshold for positive consensus when C>0 is C^2/Q; no full regression mean or rich candidate-model search needed. For an absolute restricted-optimum budget replace eps by eps+G. Misspecified restricted-class centers can change; invariant classes have a sharp quadratic proxy error for nonzero projected representer and only linear worst-case error at degeneracy. Exact one-sided orthogonal-score bias identities give a sample-split lower bound using certified nuisance errors. No automatic validity with arbitrary fitted regressions.

## B29–B31 [DERIVED; novelty unverified]
See [THRESHOLD_IDENTIFIABILITY](THRESHOLD_IDENTIFIABILITY.md). Identical full and reduced optimal risks and oracle importance vectors do not identify the full-L2 conditional-PFI consensus threshold: two Gaussian populations have thresholds 9/20 and 5/4. A near-collinear sub-Gaussian family has threshold separation >=47/128 even though n-sample KL<=1/128, proving nonuniform estimation and honest interval limitations. Direct norm concentration with certified reduced-regression errors yields a denominator-free simultaneous lower margin bound, without artificial n^-1/4 loss from generic absolute Q bounds (oracle case). No general root-n guarantee for unknown nuisances or new ratio theory.

## B32–B35 [DERIVED; novelty unverified]
See [JOINT_RANKING](JOINT_RANKING.md). A strict complete oracle order is unanimous exactly when its adjacent comparisons hold. Joint weak ranking feasibility is a different target: the exact minimum excess risk T(B) is a finite convex QP over reduced-regression contrast Gram matrices, with dual max_{lambda>=0}(2 lambda^T Bc-lambda^T BGB^T lambda). An empty unanimous partial order need not make every permutation realizable: independent Rademachers with squared coefficients (4,3,1) have all pair reversals possible at eps=2 but full reverse order costs 44/19. For even d, half coefficients squared 4 and half 1, joint reversal cost/max pair cost=d/2. A nonnegative aggregate contrast gives a complete population infeasibility witness and a conditional sample-split confidence baseline. Classical QP, isotonic regression and concentration; no new optimization theorem.

## B36–B38 [DERIVED; novelty unverified]
See [RANKING_REPRESENTATION](RANKING_REPRESENTATION.md). Every infeasible weak comparison collection has a subset of at most its contrast span rank (<=d-1) with identical minimum risk; the d-1 bound is sharp for reverse orders of independent additive signals. Explicit forbidden conjunction lists can require binom(m,k) patterns on a 2m-feature block-order family with exactly the orders having fewer than k flips feasible. This is a restricted representation lower bound, not arbitrary compression hardness. A simultaneous score-ellipsoid confidence enlargement provides inner/outer rank feasibility tests for all queried comparison systems on one event, using entrywise moment bounds and certified nuisance radii; no factorial multiplicity correction. Conservative n^-1/4 norm scale.

## B39–B41 [DERIVED; novelty unverified]
See [SIMULTANEOUS_NORM](SIMULTANEOUS_NORM.md). Bounded fitted ranking-contrast class of certified span rank r admits simultaneous absolute norm discrepancy <=B0[3 sqrt(log(2/alpha_N)+r log(1+2 sqrt(n)))+2]/sqrt(n) via sup-norm covering and scalar Bernstein. Hybrid with entrywise B38 on a split confidence budget retains all rank queries and tolerances, with fixed-rank sqrt(log n/n) rather than n^-1/4 evaluation norm scale. Empirical rank alone is insufficient; nuisance error persists. Rank-one bounded full-support family with known reduced functions yields root-n lower scale by Le Cam; no matching dimension/log-factor claim. B31 centered-score Bernstein term corrected to (16/3) B^2 t/n. Classical concentration and testing.

## v2.5 [VERIFIED; practical gate REJECTED]
See [FALSIFICATION_PROTOCOL](FALSIFICATION_PROTOCOL.md) and [FALSIFICATION_RESULTS](FALSIFICATION_RESULTS.md). Locked finite-population study of learned reduced regressions, four laws, four sample sizes, 100 replications each. B31/B38/B40 and oracle B31 each evaluated 72,000 pairwise queries: correct counts 5,666/2,158/2,670/12,521, respectively, zero wrong decisions; 0/16,800 near-threshold correct per method. High abstention even with oracle nuisances. B40 failed both locked utility criteria at n<=32768 per split. Do not claim nominal coverage from finite repeats or comparative runtime from coarse timer. No joint-order or external method benchmark.

## D1–D2 [DERIVED; novelty unverified]
See [TRANSITION_BARRIER](TRANSITION_BARRIER.md). New exploratory branch, separate from the suspended B26–B41 submission candidate. Continuous cardinality-constrained convex-risk sublevel connectivity reduces to a finite maximal-support intersection graph; edges have support-intersection optimal risk. Two disjoint k-feature Gaussian blocks with SPD covariance realize near-identical optimal predictions but an exact nonzero transition barrier for every temporary budget q<2k. Peak excess risk is L(floor((q-1)/2),ceil((q-1)/2))-L*, where L(a,b)=1/[1+a/(k+delta-a)+b/(k+delta-b)] and L*=delta/(k+delta); q=2k gives zero. Classical support geometry, explicit scoped example. No discrete replacement impossibility, no uniform covariance conditioning as delta tends to zero.

## E1–E4 [DERIVED; classical mechanisms]
See [SYMMETRY_STABILITY](SYMMETRY_STABILITY.md). For an H-invariant population and distributionally equivariant fixed-size selector, independent-run exact support agreement equals sum pi_O^2/|O| over support orbits. Sharp abstract agreement ceiling under support-level fidelity is attained by at most two orbits. Full permutation symmetry forces chance overlap even in SPD Gaussian near-identical optimal predictors. Random relabeling and undoing removes label-dependent collision concentration, with exact difference ||p-pbar||_2^2 and unchanged expected population risk under true symmetry. A TV-ball extremum bounds improvement under near symmetry. Shared-seed replicability is distinct. Classical symmetry/projection, no new stability metric claimed.

## E5 / v2.8 [DERIVED; VERIFIED diagnostic; REJECTED flagship]
See [SYMMETRY_AUDIT_PROTOCOL](SYMMETRY_AUDIT_PROTOCOL.md) and [SYMMETRY_AUDIT_RESULTS](SYMMETRY_AUDIT_RESULTS.md). Fixed positive tolerance and lexicographic first near-optimal support can converge to raw agreement 1 under exact within-group symmetry, versus shuffled 1/16 with the same limiting prediction risk. Elementary finite-support consistency. Locked simulation: 1800 independent draws, 14400 selected/refitted outputs, all BSS and forward supports invariant under paired relabeling. Tolerance-first at n=4096 symmetric law raw collision .5931 vs .0621 shuffled, matched MSE; fixed-first intentional positive control. Weakly distinguished law can yield negative raw-minus-shuffled gap, outside E3 symmetry identity. No standard-selector gap or new scientific failure beyond known order effects; gate failed.

## F1–F2 [DERIVED; novelty unverified]
See [CONSOLIDATION](CONSOLIDATION.md). Conditional log-loss difference-PFI contrast equals E[(T_k m-T_j m)s] in logit s. For a finite full-support input alphabet, unrestricted finite logits have bounded two-sided contrast at any positive excess budget iff the contrast direction vanishes on all deterministic-label atoms. Independent Bernoulli AND example yields both infinite tails at eta=0 and diverging opposite signs along eta=eps^2>0, eps->0, with the same Bayes classifications. Brier difference-PFI instead has positive full-L2 minimum for small eps in this family. Different losses, no equivalence of tolerance units. Existing MCR bounded-loss assumptions are not contradicted. Elementary label-linearity and tail arguments.

## F3–F5 [DERIVED; classical mechanisms]
See [LOG_LOSS_STABILITY](LOG_LOSS_STABILITY.md). For unrestricted logits, interior conditional label probabilities and integrable Bayes logit, directional PFI contrast width is finite at positive tolerance iff directional recession ratio R_+ is essentially bounded. Exact upper change is inf_{0<t<=1/R_+}(eps+E KL(Bern(m+t d)||Bern(m)))/t. With finite ratio and finite I=E[d^2/(m(1-m))], local change is sqrt(2 eps I)+o(sqrt(eps)). A fixed strictly stochastic independent-input law has finite I but infinite two-sided contrast range at every positive eps, even with unchanged decisions. Classical integral conjugacy and recession analysis; no priority claim.

## F6–F8 [DERIVED; classical mechanisms]
See [CLIPPING_CALIBRATION](CLIPPING_CALIBRATION.md). Probability clipping has exact Bayes-risk cost G_a=E KL(m||clip(m,a,1-a)). The clipped explanation modulus is controlled by sqrt(2e (eps-G_a) I_a)+2e (eps-G_a) R_a. On the F5 power-tail law, clipping with a=(eps/(4*4^b))^(1/(b+1)) preserves nontrivial risk slack and yields matched width rates eps^(b/(b+1)) (b<1), sqrt(eps log(1/eps)) (b=1), sqrt(eps) (b>1). Exact population calibration implies boundedness and uniform continuity of contrast at zero risk under integrable Bayes logit, with the same tail-dependent upper rates; positive L1 calibration-error tolerances do not prevent F5 infinite width. No matching calibrated lower bound. Clipping and calibration are distinct; no empirical calibration guarantee.

## Current gate
F1–F8 are retained as a scoped loss-semantics audit, but suspend this branch as a standalone flagship: classical curvature and Jensen machinery, no practical inference procedure or priority established. All previous negative gates remain. Choose a distinct research question only after concrete use-case and nearest proof-level literature comparison. No venue readiness.

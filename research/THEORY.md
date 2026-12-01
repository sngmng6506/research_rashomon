# Theory v0.1 — 2026-11-30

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
Exact Rashomon membership transfer and identical joint loss laws do not imply transfer of unanimous explanation claims (group PFI rankings). See EXPLANATION_TRANSPORT V1. Under TV(P,Q)<=delta, a source margin of Omega(delta) is necessary and sufficient (order-wise) for claim stability when membership is preserved. The bound is classical TV applied to switched losses; V1 shows it is tight. Additive structure plus group-restricted shifts allow replacement of delta by the group-marginal TV. Membership stability results (Hsu et al. ICML 2026, RID) do not imply claim stability.

## T7 [DERIVED negative] Finite-class risk coupling does not improve the order
Let F be the three-model class of V1. For every h in (0,1/8], the covariate shift between p=1/4-h and p=1/4+h has TV=2h, identical joint loss law on F, and identical R_eps for every eps in [0,1/4). The group-PFI contrast I_G - I_H equals 2(p-1/4) for both near-optimal models, hence changes by 4h = 2·TV. Therefore exact preservation of the candidate loss law does not force the contrast change to be o(delta). The V2 independent-inflation bound O(delta) is order-sharp even under this coupling. No asymptotic improvement is available from requiring the reweighting to preserve risks of a finite candidate class. This rejects the order-improvement half of the north-star conjecture; constants and moment-constrained families remain open.

## T8 [DERIVED negative] Moment constraints yield no intermediate modulus for linear group-PFI
For linear predictors and squared loss, difference-based marginal PFI is a polynomial in the cross-moment vector (b, Sigma); see M2. In the V1 family, I_G = 2p with p = E[C^2]. Preserving this single moment freezes p and therefore freezes the contrast (modulus 0). Not preserving it permits the V1 shifts of TV = 2h with contrast change 4h. There is no constraint on a proper subset of these moments that produces a rate strictly between 0 and Theta(delta): either the moments that enter the polynomial are preserved, in which case the functional is invariant, or they are not, in which case a Theta(delta) perturbation remains feasible at the same TV scale. The revised north-star conjecture therefore fails for this functional class. Any moment constraint that "controls the switched expectations" is equivalent to preserving the finite moment vector that defines them, which is a stronger and discrete condition, not a classical TV or Wasserstein modulus with an improved rate.

## T9 [DERIVED negative] Moment-constrained modulus is classical approximation
Let phi be any bounded measurable functional of the law, |phi|<=M. Let P,Q satisfy TV(P,Q)<=delta and agree on all moments (or all functions in a linear space V_k of dimension finite). Then for every v in V_k,
|phi(P)-phi(Q)| <= 2 delta * inf_{v in V_k} ||phi - v||_infty,
because <P-Q, v>=0 and |<P-Q, phi-v>| <= 2 delta ||phi-v||_infty. The right-hand side is exactly the total-variation modulus of the best approximation of phi from V_k. For conditional expectations or switched risks of non-linear models the same bound applies whenever the functional is bounded. If phi is discontinuous the approximation error stays positive and the modulus remains Theta(delta) by placing the delta-mass at a jump. In all cases the rate is the classical approximation rate under TV; it is not an explanation-specific improvement. This meets the kill criterion of the replacement conjecture.

## T10 [DERIVED negative] Likelihood-ratio plus moments collapses to implied TV
Suppose dQ/dP lies in [1/Gamma, Gamma] with Gamma=1+eps. Then TV(P,Q) <= eps/(2+eps). Any pair obeying the joint constraint of this likelihood-ratio bound and moment agreement up to order k therefore obeys TV <= delta_Gamma := eps/(2+eps). Applying T9 at this delta_Gamma yields
|phi(P)-phi(Q)| <= 2 delta_Gamma * approx_k(phi)
for any bounded functional phi. The right-hand side is the moment-approximation modulus evaluated at the total variation already implied by the likelihood-ratio bound alone. It does not improve on the minimum of (i) the pure likelihood-ratio constraint via its implied TV and (ii) the pure moment constraint at that same TV. The joint constraint is therefore not strictly stronger than the better of the two pure constraints for bounded explanation functionals. This meets the kill criterion of the second replacement conjecture.

## Candidate [HYPOTHESIS, not accepted]
Investigate the cost of certifying *joint explanation claims* from admissible data/evidence when competing near-optimal models disagree: distinguish irreducible ambiguity, insufficient information, and uncertainty due to model/target shift. A meaningful contribution must go beyond standard constrained risk gaps, confidence sets, partial orders, c-optimal design and active learning. A possible target is non-linear/nonconvex or model-class-robust claims with an explicit evidence model and matching impossibility/achievability; no theorem yet.

## Next gate
1. T7--T10 close risk coupling, pure moments, moment-plus-TV approximation, and likelihood-ratio-plus-moments for bounded explanation functionals.
2. Further constraints that are not reducible to a TV ball or to polynomial approximation (for example shape constraints on the density ratio that are not uniform bounds, or constraints on conditional laws given a sigma-algebra coarser than the features) remain formally open but have not produced a non-classical rate.
3. Do not reopen T7--T10. A new conjecture must name a constraint class that is provably not equivalent to TV or to moment matching.

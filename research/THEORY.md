# Theory — consolidated living record, 2026-12-01

This file holds the definitions and every retained negative or baseline result T1--T14. Topic notes under research/ remain as archived detail; they are not duplicated here. See NORTH_STAR.md for the conjecture history and PAPER_SKETCH.md for the honest submission assessment.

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
Exact Rashomon membership transfer and identical joint loss laws do not imply transfer of unanimous explanation claims (group PFI rankings). See EXPLANATION_TRANSPORT V1. Under TV(P,Q)<=delta, a source margin of Omega(delta) is necessary and sufficient (order-wise) for claim stability when membership is preserved. The bound is classical TV applied to switched losses; V1 shows it is tight. Additive structure plus group-restricted shifts allow replacement of delta by the group-marginal TV. Membership stability results (Hsu et al. ICML 2026, RID) do not imply claim stability. The separation is real but incremental: see T13.

## T7 [DERIVED negative] Finite-class risk coupling does not improve the order
Let F be the three-model class of V1. For every h in (0,1/8], the covariate shift between p=1/4-h and p=1/4+h has TV=2h, identical joint loss law on F, and identical R_eps for every eps in [0,1/4). The group-PFI contrast I_G - I_H equals 2(p-1/4) for both near-optimal models, hence changes by 4h = 2·TV. Therefore exact preservation of the candidate loss law does not force the contrast change to be o(delta). The V2 independent-inflation bound O(delta) is order-sharp even under this coupling. No asymptotic improvement is available from requiring the reweighting to preserve risks of a finite candidate class.

## T8 [DERIVED negative] Moment constraints yield no intermediate modulus for linear group-PFI
For linear predictors and squared loss, difference-based marginal PFI is a polynomial in the cross-moment vector (b, Sigma). In the V1 family, I_G = 2p with p = E[C^2]. Preserving this single moment freezes the contrast. Not preserving it permits the V1 shifts of TV = 2h with contrast change 4h. No intermediate rate.

## T9 [DERIVED negative] Moment-constrained modulus is classical approximation
For a bounded functional phi and pairs with TV <= delta that agree on a finite-dimensional space V_k,
|phi(P)-phi(Q)| <= 2 delta * inf_v ||phi - v||_infty.
This is the TV modulus of best approximation from V_k.

## T10 [DERIVED negative] Likelihood-ratio plus moments collapses to implied TV
A uniform likelihood-ratio bound Gamma=1+eps implies TV <= eps/(2+eps). Moment agreement at that TV reproduces T9. The joint constraint is not strictly stronger than the better pure constraint.

## T11 [DERIVED negative] Expectation-type contrasts and the unanimity gap reduce to classical IPMs
Difference-based group-PFI of a fixed model is the expectation of a fixed switched-loss function. Under an arbitrary constraint C on pairs (P,Q), the sharp modulus of this contrast is the integral probability metric generated by that function, restricted to C. The unanimity gap on a finite class with fixed membership is the minimum of finitely many such contrasts, hence the same IPM. Membership jumps are risk-boundary crossings controlled by the loss IPM (T4).

## T12 [DERIVED negative] Infinite linear class does not escape
For squared loss, L(beta)=c-2 b^T beta + beta^T Sigma beta. If every finite set of coefficient vectors has the same risks under P and under Q, then every single beta has the same risk. Probing the standard basis and the pairs +/- e_j recovers every entry of b and Sigma (classical moment estimability). Marginal PFI of every linear predictor is a polynomial in (b, Sigma), so it agrees under P and Q. Therefore no covariate shift can preserve the joint loss law of every finite subclass and still reverse a unanimous group-PFI ranking over the full linear class. V1 requires a finite class precisely because enlarging to all linear predictors destroys loss-law invariance. The infinite-class escape is closed.

## T13 [DERIVED negative] The separation is an instance of functional non-equivalence
Let F be finite. The joint loss law of F is the law of a finite-dimensional random vector. Any explanation contrast that is an expectation of a fixed bounded data function (including difference-based group-PFI of each model in F) is not, in general, a function of that law. Whenever the loss-law constraint does not fix those expectations, there exist pairs with identical loss laws and different contrasts. Under an additional TV <= delta constraint the change is at most the IPM of the switched-loss functions, and equals Theta(delta) whenever the constraint leaves a direction that moves those expectations linearly in delta. V1 is one such direction. The separation is real but incremental.

## T14 [DERIVED negative] Ratios and conditional expectations do not yield a forced cancellation
Let r = E[A]/E[B] with E[B] >= beta > 0 and A, B fixed and bounded. Under TV <= delta, |Delta r| = O(delta). In the V1 family, I_G/I_H = 4p. Moving p from 1/4-h to 1/4+h changes the ratio by 8h = 4*TV, while membership and the joint loss law are preserved. The membership constraint does not correlate the movements of the numerator and the denominator. No forced cancellation. A conditional expectation is a ratio of the same form. Exact invariance of a conditional quantity under a shift that preserves the relevant conditional law is by definition, not a cancellation forced by membership preservation. Any smooth function of finitely many expectations has worst-case modulus Theta(delta) under a membership constraint that leaves those expectations free, as in V1. The replacement conjecture is rejected.

## Candidate
None. Finite-class smooth functions of expectations are closed.

## Closed
T7--T14. Do not reopen. Attack recheck: no open conjecture; any g(E[f_1],...,E[f_k]) has modulus controlled by free directions left by membership, and V1 moves those directions at Theta(delta). Closure stands.

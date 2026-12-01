# North Star — 2026-12-01

## (a) Main research question
When does a covariate shift that preserves Rashomon membership, or the joint loss law of a finite candidate class, also preserve unanimous group-PFI claims? Can a certificate that uses the same reweighting for risk and explanation be strictly sharper than applying total variation separately to each?

## (b) Main conjecture (as posed)
For squared loss and difference-based marginal group PFI: there exist covariate shifts with TV(P,Q) ≤ δ, identical joint loss laws on a finite candidate class, and identical Rashomon membership for every tolerance below a fixed gap, such that a unanimous group-PFI ranking reverses and the contrast changes by Θ(δ). Moreover, requiring the density ratio to govern both the risk functional and the PFI functional does not reduce the worst-case contrast change below Ω(δ).

## (c) Why a positive resolution would have been a contribution
A strict improvement in order (o(δ) under coupling) would be a certificate unavailable from independent TV inflation of risk and of explanation. The membership-versus-claim separation is not implied by existing membership-stability theorems. Either half, if non-classical, would go beyond ellipsoid geometry, c-optimal design, and constrained-risk gaps.

## (d) Kill criterion
If every covariate shift of TV ≤ δ that preserves the joint loss law of a finite class still changes a group-PFI contrast by Θ(δ) in the worst case, and this is matched by an explicit construction, then coupling does not improve the order and the quantitative claim reduces to classical TV.

## Status [REJECTED on the order-improvement half]
V1 supplies the matching construction: identical joint loss laws, identical R_ε, TV = 2h, contrast change = 4h = 2·TV. Exact risk coupling does not force o(δ). The independent TV upper bound is order-sharp under the strongest finite-class risk constraint available. See THEORY T7.

## Revised conjecture [REJECTED]
Under covariate shifts constrained to preserve a declared finite set of moments (not merely TV and not the full loss law), the sharp modulus of a group-PFI contrast can be strictly smaller than the unrestricted TV modulus, with an explicit moment-determined rate that is not a corollary of TV or of ellipsoid geometry on a fixed design.

Killed by T8: for linear models and squared loss, marginal group-PFI is a polynomial in a finite cross-moment vector. Preserving those moments freezes the functional (modulus 0). Omitting any of them permits a Θ(δ) perturbation at the same TV scale (V1). No intermediate rate exists. The kill criterion applies: the constraint is equivalent to exact preservation of the defining moments, not to a refined classical perturbation bound.

## Replacement conjecture
For an explanation functional that is not a polynomial in any fixed finite moment vector (conditional group-PFI, or marginal PFI of a non-linear model class whose switched risk depends on the full conditional law), there exist moment constraints of fixed order that keep the Rashomon membership stable while forcing the explanation-contrast modulus to be o(δ) but not identically zero, with the rate determined by the approximation of the functional by its moment projection.

Kill criterion: if every such functional's modulus under moment constraints of order k is either 0 or Θ(δ) with no dependence on k, or if the rate is identical to the modulus of the best degree-k polynomial approximation under TV, reject as classical approximation theory.

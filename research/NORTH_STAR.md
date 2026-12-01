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

Killed by T8: for linear models and squared loss, marginal group-PFI is a polynomial in a finite cross-moment vector. Preserving those moments freezes the functional (modulus 0). Omitting any of them permits a Θ(δ) perturbation at the same TV scale (V1). No intermediate rate exists.

## Replacement conjecture [REJECTED]
For an explanation functional that is not a polynomial in any fixed finite moment vector, moment constraints of fixed order force the contrast modulus to be o(δ) but not zero, at a rate determined by moment projection.

Killed by T9: for any bounded functional, moment agreement plus TV ≤ δ yields modulus ≤ 2δ times the best approximation error from the moment space. This is exactly the classical approximation-theoretic TV modulus. Discontinuous functionals retain Θ(δ). The kill criterion applies.

## Second replacement conjecture
Under the joint constraint of moment agreement up to order k and a uniform likelihood-ratio bound Γ (not implied by TV alone), the modulus of a conditional group-PFI contrast is o(δ) with a rate that depends on both k and Γ and is strictly smaller than the modulus available from either constraint alone.

Kill criterion: if the joint constraint is equivalent to a smaller TV ball, or if the rate is the minimum of the pure-TV rate and the pure-moment rate, reject.

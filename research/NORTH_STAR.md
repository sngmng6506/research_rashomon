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
V1 supplies the matching construction: identical joint loss laws, identical R_ε, TV = 2h, contrast change = 4h = 2·TV. Exact risk coupling does not force o(δ). See THEORY T7.

## Revised conjecture [REJECTED]
Moment constraints yield a strictly smaller non-classical modulus. Killed by T8 (linear case: 0 or Θ(δ)) and T9 (general bounded case: classical approximation).

## Replacement conjecture [REJECTED]
Non-polynomial functionals under moment constraints have an intermediate rate from moment projection. Killed by T9.

## Second replacement conjecture [REJECTED]
Moment agreement plus a uniform likelihood-ratio bound Γ produces a modulus strictly smaller than either constraint alone.

Killed by T10: a uniform likelihood-ratio bound already implies a TV bound delta_Gamma. Moment agreement at that TV reproduces the T9 approximation modulus. The joint rate is not strictly better than the better of the two pure constraints.

## Third replacement conjecture
There exists a constraint on covariate shifts that is not equivalent to a total-variation ball, not equivalent to agreement on any fixed finite-dimensional function space, and not equivalent to a uniform likelihood-ratio bound, under which the modulus of some natural explanation contrast (group-PFI or conditional group-PFI) is o(delta) while the unconstrained TV modulus is Theta(delta), and the improvement is not a corollary of approximation theory in a TV ball.

Kill criterion: if every concrete constraint that produces o(delta) can be shown equivalent to one of the rejected classes (TV, finite moments, uniform LR, or their combination), reject and stop the transport-modulus program.

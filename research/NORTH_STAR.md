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
V1 supplies the matching construction. See THEORY T7.

## Revised conjecture [REJECTED]
Moment constraints yield a non-classical intermediate modulus. Killed by T8 and T9.

## Replacement conjecture [REJECTED]
Non-polynomial functionals under moments have a projection rate. Killed by T9.

## Second replacement conjecture [REJECTED]
Moments plus uniform likelihood ratio beat either alone. Killed by T10.

## Third replacement conjecture [REJECTED]
Some constraint inequivalent to TV, finite-dimensional agreement, and uniform LR produces a non-classical o(delta) modulus.

Killed by T11. Extended: the unanimity gap on a finite class is the minimum of finitely many expectation contrasts when membership is held fixed, hence the same IPM. When membership moves, the jump is a risk-boundary crossing controlled by the loss IPM (T4). No escape.

## Program status
Closed. No open conjecture. No replacement is proposed: every formulation of claim transport for group-PFI on a finite class reduced to a classical IPM, and the only retained non-classical statement is the separation V1/T6.

## Attack recheck
A further attack found no open conjecture to prove or kill. Reopening would require a question outside moduli of finitely many expectations of fixed data functions. None is stated. Closure stands. No replacement inside this program.

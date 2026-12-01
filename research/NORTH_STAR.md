# North Star — 2026-12-01

## (a) Main research question
When does exact Rashomon membership transfer under a pure covariate shift imply transfer of unanimous explanation claims, and is the failure a contribution beyond classical functional non-equivalence?

## (b) Main conjecture [REJECTED on novelty]
There exist a finite linear model class, squared loss, and pure covariate shifts of arbitrarily small total variation, with identical joint loss laws and identical Rashomon sets for every tolerance below a fixed gap, such that every near-optimal model reverses a unanimous difference-based group-PFI ranking and the contrast changes by Theta(delta). No prior membership-stability theorem states this failure. The matching positive certificate is the classical TV margin.

Existence stands (V1, reconfirmed in T13). Novelty rejected by T13: the separation is an instance of the classical fact that a functional outside a finite-dimensional constraint can vary while the constraint is held fixed, with the variation rate given by an IPM. Hsu and RID do not state the failure, but that does not make the instance a contribution.

## (c) Why a positive resolution would have been a contribution
Only if the separation were not reducible to functional non-equivalence under a finite constraint. It is reducible. The quantitative certificate was already classical (T7--T12).

## (d) Kill criterion
Met on the novelty half by T13. Existence half survives but is insufficient.

## Replacement conjecture
There exists an explanation functional that is not an expectation of any fixed bounded data function (for example a ratio of expectations, or a conditional expectation that is not reducible to a marginal IPM), together with a constraint on pure covariate shifts that preserves Rashomon membership of a finite class, such that the modulus of a unanimous claim is o(delta) while the TV modulus of each component expectation is Theta(delta), and the improvement is a cancellation forced by the constraint rather than a classical IPM bound.

Kill criterion: if every such functional still has worst-case modulus Theta(delta) under membership-preserving shifts, or if every apparent cancellation is an IPM on a derived function, reject and stop.

## Closed
Separation as a main contribution (T13). Order improvement (T7). Moments (T8, T9). Likelihood ratio (T10). IPM reduction (T11). Infinite linear class (T12).

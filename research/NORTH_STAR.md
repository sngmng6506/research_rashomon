# North Star — 2026-12-01 (STEP-BACK)

## (a) Main research question
When does exact Rashomon membership transfer under a pure covariate shift imply transfer of unanimous explanation claims (group-PFI rankings), and when does it fail? Is the failure only a finite-class curiosity, or does it identify a requirement strictly stronger than membership stability?

## (b) Main conjecture
There exist a finite linear model class, squared loss, and pure covariate shifts of arbitrarily small total variation, with identical joint loss laws and identical Rashomon sets for every tolerance below a fixed gap, such that every near-optimal model reverses a unanimous difference-based group-PFI ranking and the contrast changes by Theta(delta). No prior membership-stability theorem (Hsu et al. ICML 2026, RID) states or implies this failure. The matching positive certificate remains the classical TV margin Omega(delta).

## (c) Why proving it would be a contribution
Hsu Theorem 5.4 and RID address membership or reliance variability, not unanimous claim transfer. An explicit, fully specified counterexample showing that exact membership and identical loss laws can reverse a unanimous ranking is not implied by those results, nor by ellipsoid geometry, c-optimal design, or constrained-risk gaps. The contribution is the separation itself. It is not a new quantitative bound: T7--T12 show every sharpening reduces to classical TV or to an IPM. Venue readiness is not claimed; the separation is the only surviving non-classical statement.

## (d) Kill criterion
Reject if (i) V1 is invalid under standard definitions of difference-based group-PFI or of pure covariate shift, or (ii) a prior paper already states that exact membership transfer does not imply unanimous explanation-claim transfer, with a comparable construction or a general theorem. If either holds, the separation is not new and the program has no remaining contribution.

## Closed (do not reopen)
Order improvement under risk coupling (T7). Moment constraints (T8, T9). Likelihood-ratio-plus-moments (T10). IPM reduction for expectation contrasts and the unanimity gap (T11). Infinite linear class escape (T12). Geometry, support certificates, threshold inference, and risk-query branches were earlier rated classical or incremental.

## Most promising new direction if the separation is judged insufficient
A general necessary and sufficient condition for claim transport that is not equivalent to a TV or IPM margin on the switched losses, for an explanation functional that is not an expectation of a fixed data function. None is currently stated. Absent that, the program's only candidate contribution is the separation above.

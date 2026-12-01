# Paper sketch — 2026-12-01

## Title
Membership stability does not imply explanation-claim stability under covariate shift

## Main statements
No submission-ready main theorem. The strongest precise statements on record are:

1. (Separation, V1/T6) There exist squared-loss linear classes and pure covariate shifts of arbitrarily small total variation, with identical joint loss laws and identical Rashomon sets for every tolerance below a fixed gap, such that every near-optimal model reverses a unanimous group-PFI ranking. The contrast changes by Theta(delta).

2. (Sharpness, T7) Exact preservation of the candidate loss law does not improve the order: the independent TV bound O(delta) on the contrast is matched by the same construction.

3. (Reductions, T8--T10) For bounded explanation functionals, moment constraints, moment-plus-TV, and uniform likelihood-ratio-plus-moments all reduce to classical total variation or to the TV modulus of best approximation from a finite-dimensional function space. No intermediate non-classical rate was found.

## Classical vs new
Classical: ellipsoid geometry of linear contrasts (T1), c-optimal design (T5), TV perturbation of bounded expectations (V2), polynomial approximation under moment constraints (T9), likelihood-ratio implying a TV bound (T10), monotone Boolean duality for supports, paired concentration and boundary testing.
New only as a separation example: exact membership transfer plus identical loss laws do not preserve unanimous group-PFI rankings (V1). The quantitative certificate is not new.

## Nearest prior art and the delta
Hsu et al. (ICML 2026), Theorem 5.4: under a small KL covariate shift and bounded loss, membership in a Rashomon set transfers up to tolerance inflation. RID (NeurIPS 2023) studies the distribution of reliance under data variability. Neither states a result about unanimous explanation-claim transfer.
Delta: V1 shows the converse direction fails — membership can transfer exactly while a unanimous ranking reverses. This does not contradict Theorem 5.4. It does not improve any quantitative bound those papers give for membership.

## Biggest missing piece
A constraint on shifts, or an explanation functional, for which the claim-transport modulus is provably not equivalent to a TV ball, a finite-moment condition, or a uniform likelihood-ratio bound, together with a matching upper and lower bound that is not a corollary of approximation theory. Absent that, there is no main theorem beyond the separation example, and no conference readiness.

## Status
Transport-modulus program has rejected four successive sharpenings (T7--T10). Geometry, certificate, threshold, and risk-query branches were earlier judged classical or incremental. Novelty not established.

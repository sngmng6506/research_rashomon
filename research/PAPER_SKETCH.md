# Paper sketch — 2026-12-01

## Title
Membership stability does not imply explanation-claim stability under covariate shift

## Current statements
- V1/T6: identical candidate loss laws and exact membership can coexist with unanimous group-PFI ranking reversal under small pure covariate shift.
- T7: the V1 family shows worst-case linear TV sensitivity.
- A1 (TRANSPORT_AUDIT): another finite linear class has sharp quadratic unanimous-margin sensitivity under exact loss-law preservation, versus linear variation under membership preservation alone.
- A2: local first/second-order criterion for fixed finite support, unchanged membership and unique active model. Classical ingredients.
- A3–A5 (APPROXIMATE_TRANSPORT): approximate risk constraints give an LP first-order modulus plus quadratic remainder; A1 attains Theta(min(delta,r)+delta^2). Tied active models require the minimum of quadratic forms.
- A6–A8 (STATISTICAL_TRANSPORT): exact PFI modulus 8|t|delta+8delta^2, honest adaptation lower bound and matching fixed-confidence sample scaling in the specified family; finite-class U-statistic/LP certificate. Classical statistical mechanisms.
- A9–A11 (CONTINUOUS_TRANSPORT): exact loss-law sign ambiguity in homogeneous models, stochastic covariate-shift reversal and full-affine ellipsoid sufficiency. Classical lifting and moment geometry.
- T10 prior reduction of moment-plus-density-ratio constraints to TV was an upper relaxation, not equivalence.

## Nearest prior art and gap
MCR (Fisher et al., JMLR 2019) defines switched risk over two independent draws; Hsu et al. (ICML 2026) addresses membership transfer, not this specific claim modulus. The existence of second-order cancellation is not by itself a new statistical result. Need proof-level comparison with constrained sensitivity, influence-function and distributionally robust optimization literature. No submission-ready main theorem, empirical validation or established novelty.

## Next gate
B26–B38 form a scoped full-reference inference candidate. Direct EXAGREE and robust ordinal regression inspection establishes overlap in desired-rank feasibility and joint rank queries; generic joint geometry must not be claimed novel. Sparse/exponential explicit-pattern bounds are supporting results, not general representation hardness. Seek a concrete statistical improvement over simultaneous entrywise moment bounds, particularly near degeneracy or low effective rank, and consolidate if classical methods suffice. No submission-ready main theorem or venue readiness.

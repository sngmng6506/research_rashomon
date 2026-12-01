# Paper sketch — 2026-12-01

## Title
Membership stability does not imply explanation-claim stability under covariate shift

## Current statements
- V1/T6: identical candidate loss laws and exact membership can coexist with unanimous group-PFI ranking reversal under small pure covariate shift.
- T7: the V1 family shows worst-case linear TV sensitivity.
- A1 (TRANSPORT_AUDIT): another finite linear class has sharp quadratic unanimous-margin sensitivity under exact loss-law preservation, versus linear variation under membership preservation alone.
- A2: local first/second-order criterion for fixed finite support, unchanged membership and unique active model. Classical ingredients.
- T10 prior reduction of moment-plus-density-ratio constraints to TV was an upper relaxation, not equivalence.

## Nearest prior art and gap
MCR (Fisher et al., JMLR 2019) defines switched risk over two independent draws; Hsu et al. (ICML 2026) addresses membership transfer, not this specific claim modulus. The existence of second-order cancellation is not by itself a new statistical result. Need proof-level comparison with constrained sensitivity, influence-function and distributionally robust optimization literature. No submission-ready main theorem, empirical validation or established novelty.

## Next gate
Seek useful sharp certificates and statistical guarantees under approximate predictive-risk preservation. Close this branch if it is only classical quadratic sensitivity applied to PFI. No venue readiness claim.

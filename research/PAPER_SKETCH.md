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
Transport, full-reference certification (v2.5 failed utility gate), continuous transition (D1–D2 application constraint unjustified), and standalone selection symmetry (v2.8 failed locked gate) remain suspended. E1–E5 are useful diagnostics; standard BSS and forward showed no order dependence in the tested designs. No submission-ready manuscript. Consolidate by research question and assess proof-level prior art before choosing a distinct direction.

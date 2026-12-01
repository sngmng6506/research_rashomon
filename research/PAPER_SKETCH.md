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
This transport sketch remains suspended. B11–B14 in MANDATORY_INTERACTIONS are a separate research candidate: predictive interaction order 1 versus explanation order d-1, linear known-law closure versus exponential universal dimension, and approximate universal dimension lower bound. The proofs use parity and classical Hilbert geometry. Before opening a new manuscript, perform theorem-level prior-art comparison and assess whether law-adaptive direction discovery yields an explanation-specific learning problem beyond established parity/Fourier methods. No submission-ready main theorem or venue readiness.

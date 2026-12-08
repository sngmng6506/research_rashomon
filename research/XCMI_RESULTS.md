# XCMI-1 results — CMI bound on the explanation generalization gap

Protocol: `research/XCMI_PROTOCOL.md` (locked 9477969; R2 swap recorded before run).
Code: `experiments/xcmi_pilot.py`. Raw: `results/xcmi/raw_*.npz`. Summary: `results/xcmi/xcmi_pilot.json`.
Run: `OMP_NUM_THREADS=1 python experiments/xcmi_pilot.py run {S1,S2,S3,R1,R2}; python experiments/xcmi_pilot.py analyze`.

## Evaluator checks — passed
* Known-answer: estimated MI increases monotonically with signal c (0 → .337 nats at c = 1).
* Permutation null: max MI over all 108 cells with U shuffled = 0.0010 nats.
* Validity: 0/108 cells with upper bound below the lower gap estimate.

## Primary gate — **KILL** (REJECTED for practical use)
78/108 cells qualify (|gap| > 2 SE). Median Bound/|Gap| = **42.6** (> 10).
Every dataset × family median ratio exceeds 10 (range 18.9–263).

| dataset | A1 ratio | A2 ratio | A3 ratio |
|---|---|---|---|
| S1 linear, correlated pair | 70 | 84 | 30 |
| S2 nonlinear | 34 | 40 | 25 |
| S3 pure noise | 42 | 46 | (0 qualifying) |
| R1 diabetes | 20 | 25 | 19 |
| R2 Bikeshare | 154 | 263 | 83 |

Secondary (not rigorous, data-dependent M̂ = 99.9% quantile of |Δ|): median ratio 7.9.
So most of the slack comes from the worst-case range M = 2B of the clipped loss, not
from the MI estimate. A variance-sensitive (Bernstein / fast-rate) CMI bound might close
this, but that is a new, unverified claim and is **not** pursued under this gate.

## Secondary observations
* **H3 (A3 bagging lowers xCMI and gap): supported, exploratory.** A3 < A1 in MI for 92%
  of (dataset, feature) pairs (median MI ratio .27) and in |gap| for 81%.
  A2 (seed averaging) *raised* MI in 86% of pairs (median ratio 1.25), as anticipated:
  removing data-independent algorithmic noise increases dependence on the split.
  Caution: averaging regularization ≠ information (AGENTS.md); this is an empirical
  association with the MI estimate, not a mechanism.
* **Train-set LOCO is badly biased for an interpolating GBM.** E.g. S1 feature 1:
  train importance .05 vs test .43; R2 feature 1: .13 vs .60. Mean Kendall τ between
  train and test importance vectors: .04 (S1), .68 (S2), .24 (R1), .57 (R2).
  This is the known "compute importance on held-out data" advice (CLASSICAL); the bound
  is too loose to add anything quantitative to it.

## Decision
xCMI line closed at the pilot stage. The prior-art gap (no CMI bound for explanations)
is real but the straightforward bound is vacuous in practice (≈40× loose). Not rewritten
into a success; H3 recorded as exploratory only.

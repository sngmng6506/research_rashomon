# Explanation transport v0.9a — 2026-12-01

## V1 [DERIVED counterexample] Exact membership transfer does not imply explanation-claim transfer
Modify J1: C,U,V as before, X=(C+U,C-U,V), Y=C+V/2. Fixed class A=X1+X3/2, B=X2+X3/2, C_model=X2. For all p in (0,1), joint loss law assigns probability 1/2 to (1,1,1/4) and (1,1,9/4); risks (1,1,5/4). For any eps in [0,1/4), R_eps={A,B} in both source and target, and indeed R_eps is identical across p for every eps. Full-rank covariance and bounded data; same support and same deterministic conditional Y=(X1+X2)/2+X3/2. Only covariate probabilities change.

Use marginal group PFI of G={1,2} (replace both coordinates jointly with an independent copy) and H={3}. For every f in {A,B}, I_G=2p and I_H=1/2, via M2 or direct expansion. Thus PFI_G>PFI_H for *every* near-optimal model if p>1/4, and reverse strict inequality for *every* model if p<1/4. For p_minus=1/4-h, p_plus=1/4+h, 0<h<=1/8, TV(P_minus,P_plus)=2h and likelihood ratios P_plus/P_minus lie between (3/4-h)/(3/4+h) and (1/4+h)/(1/4-h), both approaching 1 as h->0. These are pure covariate shifts, not arbitrary label corruption. Therefore arbitrarily small covariate shifts can reverse unanimous explanation claims even under exact loss-law preservation and membership transfer. Margins vanish with h: this does NOT assert large fixed-margin reversals under vanishing shift. Group PFI is predictive reliance, not causal importance. Fixed class only, not full linear class; adding all linear predictors destroys the exact loss-law invariance argument.

## V2 [CLASSICAL baseline] Margin is necessary for small-shift guarantees
For fixed model f, a marginal group PFI is a switched loss expectation under P x P minus original risk under P. If both losses in [0,B] over relevant product support, TV(P,Q)<=delta gives |I_G^P-I_G^Q|<=3B delta by TV(P x P,Q x Q)<=2delta. Thus each group contrast changes by <=6B delta. For unchanged Rashomon membership, unanimous source contrast margin >6B delta ensures transfer. For membership expansion, require margin on a source outer set covering target candidates (use risk tolerance inflation). Elementary total variation bound; not novelty. The V1 reversal does not contradict it.

## V3 [VERIFIED exact arithmetic]
experiments/shift_claim.py executed locally: 12 source/target pairs, h=2^-k, k=3..14; identical supports, conditional mechanism, loss-vector laws, PFI formula and exact density-ratio/TV checks passed. Not an empirical ML benchmark.

## V4 [DERIVED] Claim stability is strictly stronger than membership stability
Hsu et al. (ICML 2026) and RID study stability of Rashomon membership or the distribution of reliance under data shifts.
V1 shows that exact membership transfer (R_eps(P)=R_eps(Q)) and identical joint loss laws do not imply transfer of unanimous group-PFI rankings.
Thus membership stability does not entail explanation-claim stability.
The separation holds for pure covariate shifts with bounded density ratios and vanishing TV distance.
This does not contradict prior membership results; it identifies an additional requirement (source margin Omega(delta)) for claim transport.

Under general covariate shifts the certificate requires source margin Omega(delta) and is order-wise sharp by the V1 construction.
Under additive models with group-restricted shifts the TV distance may be replaced by the group-marginal TV delta_G; the Omega(delta_G) lower bound remains tight.
Local/conditional group-PFI claims are at least as fragile (same order, potentially worse constants).

## Gate [UPDATED]
Sharp certificates for unanimous explanation claims under risk-constrained covariate shifts reduce to classical TV (or projected TV) margin requirements. No improvement beyond independent inflation found in the linear/squared-loss setting. Membership stability (Hsu, RID) is insufficient for claim stability. Novelty is the explicit separation, not a new quantitative bound. No conference readiness.

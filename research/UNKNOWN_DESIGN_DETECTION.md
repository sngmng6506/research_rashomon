# Unknown-design detection v4.7 — 2026-12-01

[DERIVED scoped consequence; CLASSICAL mixture testing]. All prior negative gates unchanged. This is not a new applied trial. B15–B18 studied adaptive subspace recovery, B6–B7 dense categorical testing. Here ask the narrower detection-only question on the existing B15 parity family: is a declared population consensus false, without identifying the missing direction? No novel information-theoretic machinery.

## Setup and exact verdicts
Uniform binary cube U; alternatives P_S=U(1+rho X1 chi_S), with S subset of {2,...,d}, |S|>=2, known 0<rho<=.5, unknown S among M=2^(d-1)-d candidates. Y=X1 deterministically, known mean m=X1. Can equivalently add common independent label noise; labels carry no information about S conditional on X. All alternatives and U have equal first and second moments, so squared risks of EVERY affine predictor agree, but not the joint law of realized individual losses. No claim of equality of all loss distributions. Additive space V=span(1,X1,...,Xd); all contain Bayes mean. Use conditional independent-donor difference PFI, contrast I1-I2, common Bayes-relative eps=1-rho^2/2 in (1-rho^2,1). 
Under U, representer v=2X1, full and additive minimum 2(1-sqrt(eps))>0. Under P_S, v=2(X1-rho chi_S), center 2(1-rho^2), full norm 2 sqrt(1-rho^2), additive projected norm 2(1-rho^2) (pairwise orthonormality; E[chi_S X1]=rho and all other additive inner products zero). Hence additive minimum 2(1-rho^2)(1-sqrt(eps))>0, full minimum 2(1-rho^2)-2 sqrt(eps(1-rho^2))<0. Bayes contrast positive, so full range has both strict signs. Every alternative has the SAME full interval and verdict, independent of S. Thus detecting consensus failure does not logically require identifying S.

## J4 [DERIVED via classical orthogonal likelihood mixture] Detection-only sample lower bound
Let test reject U, with type-I <=alpha and worst-case type-II <=alpha for P_S, 0<alpha<1/2. Let Q_n=M^-1 sum_S P_S^n. Orthogonal characters g_S=X1 chi_S have E_U g_S=0 and E_U g_S g_T=1_{S=T}. The n-sample likelihood L_S=prod_l(1+rho g_S(X_l)), and E_U^n L_S L_T=(1+rho^2 1_{S=T})^n. Thus exactly chi^2(Q_n||U^n)=((1+rho^2)^n-1)/M. Sum of simple-null and mixture alternative errors >=1-TV; TV<=.5 sqrt(chi^2). Necessarily
n >= log(1+4M(1-2alpha)^2)/log(1+rho^2).
The same applies to any randomized procedure correctly returning the respective consensus/conflict verdict with probability >=1-alpha on every law. Abstentions must count as failures for this statement; an always-abstain honest certificate is not excluded. This is a classical second-moment testing bound, not a lower bound for arbitrary designs, active queries or all conditional-PFI tasks.

## J5 [DERIVED matched upper]
Reject U if max_S n^-1 sum_l g_S(X_l)>=rho/2. Hoeffding and union bound give type-I <=M exp(-n rho^2/8), worst-case type-II <=exp(-n rho^2/8). Thus n>=8 log(M/alpha)/rho^2 sufficient; known S only requires the same bound with M=1. For fixed alpha in (0,1/2), rho<=.5 and M>=1, lower/upper match order Theta(log(1+M)/rho^2). When all subsets allowed M grows exponentially with d, detection alone takes Theta(d/rho^2) samples despite identical prediction mean and exact adequacy; no search for S required by task, but this upper implementation enumerates S and is not a polynomial-time algorithm. Compared to B16/B17 at q=1, same order but weaker task and independent proof: a test need not return a subspace. No claim of a novel LPN result. If only a known direction is possible then M=1 and the log-dimension factor disappears. rho changes the verdict separation and eps together; no fixed-eps uniform rate as rho->0 asserted. 
For rho=.3, alpha=.05, eps=.955, necessary rounded-up lower and sufficient rounded-up upper sample counts:
|d|lower|upper|
|---:|---:|---:|
|4|31|390|
|8|70|692|
|16|135|1191|
|32|263|2177|
|64|521|4148|
These are bounds, not exact minimum sample sizes or measured detection power. Numeric M at d=64 in JSON is approximate due to JS number precision; log sample counts evaluated at floating precision. Exact symbolic count is 2^(d-1)-d.

## Verification [VERIFIED]
Executed JS function on d=3..7, rho=.1,.3,.5: 12189 likelihood inner-product checks, 14856 exhaustive sample-sequence summands (d<=4,n<=3) for exact mixture chi-square, 297 conditional donor-mean / projection / consensus checks. No simulated power, real data, learned operator, full checkout or CI. Source and JSON stored in experiments/unknown_design_detection.mjs and experiments/results/unknown_design_detection_v47.json. Proofs establish the general result, not the finite grid.

## Prior art and decision
Retrieved indexed excerpts of [An improved algorithm for learning sparse parities in the presence of noise](https://www.sciencedirect.com/science/article/pii/S0304397521002516), [Finding Skewed Subcubes Under a Distribution](https://drops.dagstuhl.de/storage/00lipics/lipics-vol151-itcs2020/LIPIcs.ITCS.2020.84.pdf#page=21), [Sparse Uniformity Testing](https://arxiv.org/abs/2109.10481). These establish related noisy parity and distribution-testing literature; no PDF theorem audit or exact novelty comparison. J4–J5 reuse B15 family and classical likelihood mixture/union bound; no independent manuscript contribution established. Prior v2.5/v2.8/v4.2 failures binding. Preserve this distinction between detection and direction recovery as a diagnostic; stop parity/statistical variants without independently motivated practical target and proof-level gap. No external application or TOP conference readiness.

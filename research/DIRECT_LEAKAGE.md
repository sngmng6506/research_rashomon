# Direct explanation leakage v4.5 — 2026-12-01

[DERIVED diagnostic; CLASSICAL inference]. No new applied trial, no reopening v4.2 or v2.5. The estimand changes: detect a missing explanation direction, NOT jointly establish predictive adequacy and ranking disagreement.

## J: Common risk cap anchored to the smaller class
Squared population loss, known design law, conditional independent-donor difference PFI. Let P be the orthogonal projection onto a closed linear candidate class V in L2, m the conditional mean, G=||(I-P)m||^2, A=2(T_k-T_j), v=A m. T_j=E[.|X_-j] is self-adjoint, hence A is self-adjoint. Set the common absolute risk cap to L_V*+e with e>0, NOT L_Bayes*+e. The full class radius is sqrt(e+G), the V radius about Pm is sqrt(e). Exact halfwidth deficit:
D=sqrt(e+G)||v||-sqrt(e)||Pv||.
This is nonnegative by nesting, and is zero iff v=0 or both G=0 and (I-P)v=0. For a fixed unit w orthogonal to V, theta=<w,v>=<A w,m>. If R=||v||>0,
D>=sqrt(e)(R-||Pv||)=sqrt(e)|| (I-P)v ||^2/(R+||Pv||)>=sqrt(e) theta^2/(2R).
If R=0, D=0. Thus theta!=0 proves a strictly positive halfwidth deficit even without first certifying small G. This does not establish that G is small, quantify an endpoint/sign reversal, or guarantee practical magnitude. A null witness may miss other leakage directions. For a prespecified common Bayes-relative cap eps, V may be empty; the argument above uses a different anchor deliberately. No new ellipsoid optimizer.

## Exact fixed-design witness test
Finite support K, fixed known masses p_i=n_i/n>0, replicated independent Gaussian observations of cell means m_i, common unknown variance sigma^2. In Euclidean weighted coordinates z_i=sqrt(p_i)m_i, A and P are conjugated by the weight map; w unit, b=A w. Cell-mean estimator zhat~N(z,sigma^2 I/n). If b!=0, theta_hat=b^T zhat; pooled pure error s2 is independent and (n-K)s2/sigma^2~chi2(n-K). Thus theta_hat/sqrt(s2||b||^2/n) has central t(n-K) under theta=0 and noncentral t otherwise (noncentrality sqrt(n)*theta/(sigma||b||)). Standard general-linear-contrast test; rejecting gives evidence of D>0 at level alpha since D=0 implies theta=0. If b=0 no test has power for that direction. w and design must be fixed independently of evaluation labels (e.g. separate training); adaptive selection without correction is invalid. For a quantitative lower confidence bound on D, a simultaneous lower bound on |theta| and finite upper bound on R suffice by the inequality; not implemented or evaluated here. No random-design, heteroskedastic or learned-operator guarantee. The whole missing-direction null could instead be tested via a classical general linear F hypothesis, not implemented here.

## VERIFIED prospective control
Parity law p(x)=(1+rho prod x)/2^d, rho=.5, d=3,4,6,8; V additive, contrast j=1,k=2, w=(prod_{i!=1} X_i-rho X1)/sqrt(1-rho^2), e=.1, sigma^2=.6, alpha=.05. Design counts n=2K*mult, mult=1,2,4,8 are integers (1 or 3 times mult). w fixed from design, not from simulated labels. For m=X1, G=0, theta=-2rho sqrt(1-rho^2), ||A w||=2 sqrt(1-rho^2), so noncentrality=-rho sqrt(n/sigma^2). m=X3 is a true zero-contrast control; m=X2 has positive D but theta=0 (wrong witness); m=X1+prod_{i!=1} X_i has G=.75 and large D. All use identical test. This is an oracle-design example, not a generic witness discovery method.
d=4, n=32:
|mean|G|D (halfwidth)|theta|exact rejection|MC rejection|
|---|---:|---:|---:|---:|---:|
|X1|0|.073381|-.866025|.928526|.92690|
|X3|0|0|0|.05|.04950|
|X2|0|.073381|0|.05|.04995|
|X1+prod_{i!=1} X_i|.75|2.291522|-2.598076|1|1|
d=4, n=64: X1 power .999027 (MC .99895). 16 population configurations, 64 power cells, 20,000 independent t-pivot draws per cell (1,280,000 total), seed 20261208. Max absolute MC discrepancy .005366; all assertions passed. Code experiments/direct_leakage.py executed locally; output JSON SHA256 b019306c9e50f23e072a7e621122451855fe59a5783102857968dfa131d72ef3 (17,103 bytes, regenerate with script). Local source Git blob 0fb702c2c66a6315d5ecc335805986e6734a4322. No full CI or actual model fitting.

## Prior art and decision
Retrieved [general linear hypotheses, contrasts and estimability](https://chikuang.github.io/course/stat8561/09.html), [R general linear hypothesis test](https://search.r-project.org/CRAN/refmans/gmodels/help/glh.test.html), [Fisher et al. MCR](https://pmc.ncbi.nlm.nih.gov/articles/PMC8323609/) and [Hooker et al. conditional replacement](https://link.springer.com/article/10.1007/s11222-021-10057-z) indexed excerpts. Classical linear contrast inference and existing conditional PFI; no full proof-level novelty exclusion. The v4.4 512-observation adequacy result and the 32-observation directional test address DIFFERENT nulls and designs; no matched sample-efficiency claim. A high-power leakage test may detect strongly misspecified models, and a null witness cannot certify completeness. No scientific requirement for this oracle direction established, no learned witness method, no reopening prior negative gates. Preserve diagnostic; close generic planning work. No TOP conference readiness.

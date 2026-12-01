# Metric inversion audit v3.4 — 2026-12-01

Follow-up to H1–H3. The concrete target is MR1 FS/FS_rank of Spieker et al. (https://arxiv.org/abs/2606.06056), Section III-B directly rechecked in rendered full text: equal additive input perturbations, top/bottom absolute attribution rank test and Spearman rank comparison. The paper also reports AOPC and other relations; this audit is NOT a reproduction of the full pipeline, nor an empirical comparison of SHAP and LIME on its datasets. Authors qualify violation interpretations. Related evaluation-target dependence and metric sanity checks already studied by Yeh et al. (https://arxiv.org/abs/1901.09392, directly opened abstract/introduction) and Tomsett et al. (https://arxiv.org/abs/1912.01451, search result/abstract). No general metric-gaming novelty claim.

## H4 [DERIVED diagnostic] MR1 can strictly favor inaccurate SHAP even under efficiency
Independent centered standardized continuous inputs, affine centered f=b^T X, all b_i positive and distinct. Exact conditional/interventional SHAP is phi_i=b_i X_i. Define a deliberately different contribution vector psi_i=b_i f/sum b. Both satisfy efficiency sum_i a_i=f, have zero mean, and respect feature relabeling; a zero coefficient receives zero attribution if allowed. But psi is not the Shapley value in general. For f !=0 (a.s.), its absolute ordering is exactly the coefficient ordering, so FS=FS_rank=1 for any fixed nonzero equal coordinate shift. Exact SHAP need not score 1 (H1). Expected squared vector error to exact SHAP is
E||psi-phi||_2^2 = sum b_i^2 - 2 sum b_i^3/sum b_i + (sum b_i^2)^2/(sum b_i)^2.
This follows from covariance identity and the Frobenius norm of b b^T/(sum b)-diag(b). It is positive for d>=2 with positive coefficients (nonzero off-diagonal entries). Completeness/efficiency alone cannot fix MR1 target mismatch. This is a diagnostic construction, not a proposed explanation method or a failure of sensitivity as a distinct target.

For d=2, b1>b2>0, let a_lambda=(1-lambda)phi+lambda psi for lambda in [0,1]. Sum remains z=f. For z!=0, absolute rank a1>a2 in magnitude iff z(a1-a2)>0 (difference of squares). The product equals (1-lambda)z(phi1-phi2)+lambda (b1-b2)z^2/(b1+b2). Every initially correct sensitivity rank remains correct; any initially incorrect rank becomes correct once lambda exceeds a threshold <1. Thus population FS is nondecreasing and ends at 1, while squared SHAP error increases exactly as 4 lambda^2 (b1 b2/(b1+b2))^2. For jointly independent normals (or conditional Gaussian mixture components) z and a1-a2 are centered bivariate normal; FS=1/2+asin(correlation)/pi (including degenerate endpoint). FS_rank=2FS-1 for two features. H4 is an explicit inversion, not an impossibility for arbitrary metrics or nonlinear models.

## H5 [CLASSICAL matched reference check]
For this independent affine model, replace coordinate by its population mean (zero), keep other coordinates fixed, and calculate signed output change. The resulting target is exactly phi_i. Mean squared deviation of a_lambda from this independently specified reference is exactly its SHAP MSE, increasing rather than decreasing with lambda. This check measures the stated attribution semantics, unlike equal-shift ranks. For interactions, single replacement is generally NOT Shapley; coalition averages are needed. No universal evaluation metric claimed.

## Verified diagnostic
Five affine population models b=(2,1),(1.9,1),(2.1,1),(2,.9),(2,1.1) are within additive squared-risk tolerance .01 of m=2X1+X2 under all three distributions (independent, variance one). Three laws: standard normal; standardized mixture on X1 (delta=.05,sigma=.2); H1 extreme mixture on X1 (.001,.001); X2 standard normal. Five lambda values 0,.25,.5,.75,1. Analytic expectations, not sampled model training. Executed 75 population configurations, 375 vector identity cases and 154 general-d finite-vector cases; analytic formulas establish claims, not grid counts. General-d MSE verification uses standardized uncorrelated finite axes only for arithmetic, not to verify continuous rank statements. Exact numeric results in experiments/results/metric_inversion_v34.json.
- normal, lambda=0: FS=0.704833, SHAP MSE=0.000000.
- normal, lambda=0.25: FS=0.731297, SHAP MSE=0.111111.
- normal, lambda=0.5: FS=0.774437, SHAP MSE=0.444444.
- normal, lambda=0.75: FS=0.852416, SHAP MSE=1.000000.
- normal, lambda=1: FS=1.000000, SHAP MSE=1.777778.
- moderate, lambda=0: FS=0.276513, SHAP MSE=0.000000.
- moderate, lambda=0.25: FS=0.302014, SHAP MSE=0.111111.
- moderate, lambda=0.5: FS=0.366388, SHAP MSE=0.444444.
- moderate, lambda=0.75: FS=0.638257, SHAP MSE=1.000000.
- moderate, lambda=1: FS=1.000000, SHAP MSE=1.777778.
- heavy, lambda=0: FS=0.002262, SHAP MSE=0.000000.
- heavy, lambda=0.25: FS=0.002422, SHAP MSE=0.111111.
- heavy, lambda=0.5: FS=0.002900, SHAP MSE=0.444444.
- heavy, lambda=0.75: FS=0.501131, SHAP MSE=1.000000.
- heavy, lambda=1: FS=1.000000, SHAP MSE=1.777778.

## Decision
The explicit incorrect-SHAP positive control beats exact SHAP on MR1 while preserving efficiency. This is a stronger unit-test specification than H1 alone. But it only demonstrates a known semantic mismatch with a deliberately constructed control. It does not establish that SHAP/LIME rankings or conclusions in the published empirical pipeline reverse, nor prove a new contribution beyond existing metric sanity checks. All prior negative gates unchanged. Close this follow-up as a diagnostic and stop expanding this branch absent new real pipeline evidence. No manuscript readiness; no independent checkout/CI or empirical library benchmark.
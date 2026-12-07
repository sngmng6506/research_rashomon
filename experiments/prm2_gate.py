"""Evaluate the locked PRM-2 gate from experiments/results/prm2_heldout.json."""
import json, sys
import numpy as np

res = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "experiments/results/prm2_heldout.json"))
GATE = ["boston", "auto", "carseats", "credit", "fair", "randhie"]
summary = {}
for eps in [.01, .05, .10]:
    rows = {}
    for name, d in res.items():
        recs = [next(r for r in s if r["eps"] == eps) for s in d["splits"]]
        withc = [r for r in recs if r["pareto"][0] > 0]
        pf = [r["pareto"][1] / r["pareto"][0] for r in withc]
        tk = [r["topk"][1] / r["topk"][0] for r in withc if r["topk"][0] > 0]
        rd = [r["random_mean_fcr"] for r in withc if r["random_mean_fcr"] is not None]
        rows[name] = dict(
            p=d["p"], mean_R=float(np.mean([r["R"] for r in recs])), mean_k=float(np.mean([r["k"] for r in recs])),
            splits_with_claims=len(withc), mean_claims=float(np.mean([r["pareto"][0] for r in recs])),
            pareto_fcr=float(np.mean(pf)) if pf else None,
            topk_fcr=float(np.mean(tk)) if tk else None,
            random_fcr=float(np.mean(rd)) if rd else None,
            splits_with_false=sum(r["pareto"][1] > 0 for r in recs),
            topk_equals_pareto=sum(r["same_topk_as_pareto"] for r in recs))
    g = [rows[n] for n in GATE]
    val = lambda x: -1.0 if x is None else x
    fcrs = [val(r["pareto_fcr"]) for r in g]
    g1 = float(np.median(fcrs)) >= .25 and sum(r["splits_with_false"] >= 5 for r in g) >= 4
    dr = [val(r["pareto_fcr"]) - val(r["random_fcr"]) for r in g]
    dt = [val(r["pareto_fcr"]) - val(r["topk_fcr"]) for r in g]
    g2 = sum(x >= .10 for x in dr) >= 4 and sum(x >= .10 for x in dt) >= 4
    summary[str(eps)] = dict(rows=rows, median_pareto_fcr=float(np.median(fcrs)),
                             pareto_minus_random=dict(zip(GATE, dr)), pareto_minus_topk=dict(zip(GATE, dt)),
                             G1=g1, G2=g2, primary=(eps == .05))
json.dump(summary, sys.stdout, indent=1)

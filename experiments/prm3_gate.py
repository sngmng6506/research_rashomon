"""Evaluate the locked PRM-3 gate from experiments/results/prm3_raw.json."""
import json, sys
import numpy as np

res = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "experiments/results/prm3_raw.json"))
out = {}
for fam in ["F1", "F2"]:
    for eps in [.05, .10]:
        for k in [5, 10]:
            rows = {}
            for name, d in res.items():
                recs = [next(r for r in s if r["eps"] == eps and r["k"] == k) for s in d[fam]]
                ok = [r for r in recs if r["eligible"] and r["top"][0] > 0 and r["rand_fcr"] is not None]
                row = dict(eligible_splits=sum(r["eligible"] for r in recs), splits_with_top_claims=len(ok),
                           mean_R=float(np.mean([r["R"] for r in recs])))
                if len(ok) >= 3:
                    tf = [r["top"][1] / r["top"][0] for r in ok]
                    rf = [r["rand_fcr"] for r in ok]
                    row.update(eligible=True, top_fcr=float(np.mean(tf)), rand_fcr=float(np.mean(rf)),
                               D=float(np.mean(tf) - np.mean(rf)),
                               top_claims=float(np.mean([r["top"][0] for r in ok])),
                               rand_claims=float(np.mean([r["rand_claims"] for r in ok])),
                               top_div=float(np.nanmean([np.nan if r["top_div"] is None else r["top_div"] for r in ok])),
                               rand_div=float(np.nanmean([np.nan if r["rand_div"] is None else r["rand_div"] for r in ok])))
                else:
                    row["eligible"] = False
                rows[name] = row
            Ds = [r["D"] for r in rows.values() if r["eligible"]]
            n = len(Ds)
            verdict = "INCONCLUSIVE" if n < 6 else (
                "PASS" if np.median(Ds) >= .10 and np.mean(np.array(Ds) > 0) >= .75 else "FAIL")
            out[f"{fam}_eps{eps}_k{k}"] = dict(rows=rows, n_eligible=n,
                                               median_D=float(np.median(Ds)) if Ds else None,
                                               frac_D_positive=float(np.mean(np.array(Ds) > 0)) if Ds else None,
                                               verdict=verdict, primary=(eps == .05 and k == 5))
# Splits where no Random-k draw produced a claim have undefined Random-k FCR and are excluded (protocol definition).
json.dump(out, sys.stdout, indent=1)

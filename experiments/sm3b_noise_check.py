"""EXPLORATORY (after the SM-3b gate): size of small-stage U-hat error relative to eps."""
import json, numpy as np
names=["diabetes","boston","auto","carseats","credit","fair","randhie","Computers","Housing","Clothing","Somerville","Diamond","Hdma","Pima.te","biopsy"]
out={}
for n in names:
    d=json.load(open(f"experiments/results/sm3b/{n}.json")); r=[];zero=[];rs=[];rl=[]
    for sd in d["seeds"]:
        us,ul=np.array(sd["small"]["U1"]),np.array(sd["large"]["U1"]); r+=list(np.abs(us-ul)/sd["small"]["eps"]); zero+=list(us<=sd["small"]["eps"]); rs.append(sd["small"]["R"]); rl.append(sd["large"]["R"])
    out[n]=dict(median_abs_err_over_eps=float(np.median(r)),frac_U_small_below_eps=float(np.mean(zero)),R_small=float(np.mean(rs)),R_large=float(np.mean(rl)))
    print(f"{n:11s} median|U25-U100|/eps={out[n]['median_abs_err_over_eps']:.2f}  share U25<=eps={out[n]['frac_U_small_below_eps']:.2f}  |R| small={out[n]['R_small']:.0f} large={out[n]['R_large']:.0f}")
json.dump(out,open("experiments/results/sm3b_noise_check.json","w"),indent=1)

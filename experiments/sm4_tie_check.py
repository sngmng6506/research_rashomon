"""EXPLORATORY (after the SM-4 gate): separate tie-driven incomparability (no model orders the pair strictly
in one direction; minority share 0) from reversal-driven incomparability (both signs present)."""
import json, itertools, numpy as np
from sklearn.metrics import roc_auc_score
names=["diabetes","boston","auto","carseats","credit","fair","randhie","Computers","Housing","Clothing","Somerville","Diamond","Hdma","Pima.te","biopsy"]
out={}
for n in names:
    d=json.load(open(f"experiments/results/sm4/{n}.json")); tie=rev=0; lab=[]; s=[]; r=[]
    for sd in d["seeds"]:
        A,B=sd["A"],sd["B"]
        for i,j in itertools.combinations(range(sd["p"]),2):
            incB=B["incomparable"][i][j]; mB=B["minority"][i][j]
            if incB and mB==0: tie+=1; continue          # tie-driven: drop from the reversal analysis
            if incB: rev+=1
            lab.append(int(incB)); s.append(-max(A["U1"][i],A["U1"][j])); r.append(A["minority"][i][j])
    row=dict(tie_driven=tie,reversal_driven=rev,comparable=len(lab)-rev)
    if 0<sum(lab)<len(lab) and sum(lab)>=5:
        row.update(auc_sm1=roc_auc_score(lab,s),auc_retest=roc_auc_score(lab,r))
    out[n]=row
    print(n.ljust(11),row)
el=[v for v in out.values() if "auc_sm1" in v]
print("datasets with >=5 reversal cases:",len(el),"| median AUC SM1",round(float(np.median([v['auc_sm1'] for v in el])),3),"retest",round(float(np.median([v['auc_retest'] for v in el])),3),"| SM1-retest >= .05 in",sum(v['auc_sm1']-v['auc_retest']>=.05 for v in el))
print("share of B-incomparable pairs that are tie-driven:",round(sum(v['tie_driven'] for v in out.values())/sum(v['tie_driven']+v['reversal_driven'] for v in out.values()),3))
json.dump(out,open("experiments/results/sm4_tie_check.json","w"),indent=1,default=float)

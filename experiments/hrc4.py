import numpy as np
from itertools import product, combinations
from math import factorial
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import log_loss
from scipy.special import expit, xlogy
import json, sklearn, scipy
D=4; GRID=np.array(list(product([-1,0,1],repeat=D))); M=len(GRID); PAIRS=list(combinations(range(D),2)); NTRAIN=96; NCAL=64; NTASK=240; SEED=81231
# Known uniform product grid; exact conditional projections.
P={}
for mask in range(1<<D):
    cols=[j for j in range(D) if mask>>j&1]; a=GRID[:,cols]; P[mask]=np.all(a[:,None,:]==a[None,:,:],axis=2).astype(float); P[mask]/=P[mask].sum(1,keepdims=True)
FULL=(1<<D)-1; RED=[P[FULL^(1<<j)] for j in range(D)]
BASE=np.column_stack([GRID,GRID**2-2/3]); EXT=np.column_stack([BASE]+[GRID[:,i]*GRID[:,j] for i,j in PAIRS]);
def H(p): return -xlogy(p,p)-xlogy(1-p,1-p)
def cmi(p): return np.array([np.mean(H(a@p)-H(p)) for a in RED])
def shap_exact(p):
    vals={s:a@p for s,a in P.items()}; phi=np.array([sum(factorial(s.bit_count())*factorial(D-s.bit_count()-1)/factorial(D)*(vals[s|(1<<j)]-vals[s]) for s in P if not s>>j&1) for j in range(D)]).T
    assert np.allclose(phi.sum(1),p-p.mean(),atol=1e-12)
    return np.abs(phi).mean(0)
def loss(y,p):
    p=np.clip(p,1e-8,1-1e-8);return -y*np.log(p)-(1-y)*np.log1p(-p)
def diff(v):return np.array([v[i]-v[j] for i,j in PAIRS])
def norm(v):return v/(np.sum(np.abs(v))+1e-12)
def run_task(rng):
    # heterogeneous random linear, nonlinear additive, interaction tasks, permuted feature roles
    family=int(rng.integers(3)); coef=rng.normal(size=EXT.shape[1]);coef[:D]*=.85;coef[D:2*D]*=([0,1.5,1][family]);coef[2*D:]*=([0,0,1.6][family]);p=expit(EXT@coef+rng.normal(scale=.4));truth=cmi(p)
    ti=rng.integers(M,size=NTRAIN);ci=rng.integers(M,size=NCAL); y=rng.binomial(1,p[ti]);yc=rng.binomial(1,p[ci]);
    if len(np.unique(y))<2 or len(np.unique(np.r_[y,yc]))<2:return None
    lr=LogisticRegression(C=1).fit(GRID[ti],y);gam=LogisticRegression(C=1).fit(BASE[ti],y);tree=HistGradientBoostingClassifier(max_iter=20,max_leaf_nodes=7,min_samples_leaf=8,l2_regularization=1,random_state=0).fit(GRID[ti],y)
    probs=np.array([lr.predict_proba(GRID)[:,1],gam.predict_proba(BASE)[:,1],tree.predict_proba(GRID)[:,1]])
    # GAM identity on logit scale; categorical additive quadratic spans all 3-level univariate effects.
    gam_terms=GRID*gam.coef_[0,:D]+(GRID**2-2/3)*gam.coef_[0,D:]; reports=np.array([np.abs(lr.coef_[0])*np.sqrt(2/3),np.sqrt(np.mean(gam_terms**2,axis=0)),shap_exact(probs[2])]);R=np.stack([diff(norm(r)) for r in reports],axis=1)
    # Matched A uses all frozen grid predictions, but only declared summaries, plus paired independent calibration losses.
    aa=[]
    for pred in probs:
        aa.extend([diff(cmi(pred)), diff(np.array([np.mean(loss(yc,(a@pred)[ci])-loss(yc,pred[ci])) for a in RED]))])
    # data-only featurewise marginal association and empirical cell CMI smoothed via Beta(1,1)
    idx=np.r_[ti,ci];yy=np.r_[y,yc];counts=np.bincount(idx,minlength=M);pos=np.bincount(idx,weights=yy,minlength=M);emp=(pos+1)/(counts+2)
    aa.extend([diff(cmi(emp)),diff(np.array([np.var([yy[GRID[idx,j]==v].mean() if np.any(GRID[idx,j]==v) else yy.mean() for v in [-1,0,1]]) for j in range(D)]))]); A=np.stack(aa,axis=1)
    direct=LogisticRegression(C=1).fit(EXT[idx],yy); directscore=cmi(direct.predict_proba(EXT)[:,1]); stack=LogisticRegression(C=1).fit(probs[:,ci].T,yc) if len(np.unique(yc))==2 else None
    stackscore=cmi(stack.predict_proba(probs.T)[:,1]) if stack is not None else cmi(probs.mean(0))
    # Base model performance used for weighted rank aggregation, not true importance.
    ranks=np.array([np.argsort(np.argsort(r)) for r in reports]); w=np.exp(-np.array([loss(yc,pred[ci]).mean() for pred in probs]));w/=w.sum();
    scores={'linear':diff(reports[0]),'gam':diff(reports[1]),'tree_shap':diff(reports[2]),'rank_mean':diff(ranks.mean(0)),'rank_weighted':diff(w@ranks),'direct_full':diff(directscore),'stack':diff(stackscore)}
    return A,R,diff(truth),scores,family
rng=np.random.default_rng(SEED); tasks=[]
while len(tasks)<NTASK:
    t=run_task(rng)
    if t is not None:tasks.append(t)
    if len(tasks)%60==0:print('tasks',len(tasks),flush=True)
# Predeclared held-out tasks: first 120 train, last 120 test, no tuning on test.
A=np.concatenate([x[0] for x in tasks]);R=np.concatenate([x[1] for x in tasks]);gaps=np.concatenate([x[2] for x in tasks]);Y=(gaps>0).astype(int); valid=np.abs(gaps)>1e-12; cut=120*len(PAIRS); tr=np.arange(len(Y))<cut;te=~tr;tr&=valid;te&=valid
# feature-label swap augmentation for coherent orientation in pairwise probabilities
def fit_predict(X):
    xt=X[tr];yt=Y[tr];mod=make_pipeline(StandardScaler(),LogisticRegression(C=1,fit_intercept=False));mod.fit(np.r_[xt,-xt],np.r_[yt,1-yt]);return mod.predict_proba(X)[:,1]
# HRC conditional innovation is a restricted linear representation, compared to generic joint logistic.
reg=Ridge(alpha=1,fit_intercept=False).fit(np.r_[A[tr],-A[tr]],np.r_[R[tr],-R[tr]]);V=R-reg.predict(A)
ps={'A_only':fit_predict(A),'R_only':fit_predict(R),'generic_joint':fit_predict(np.c_[A,R]),'HRC_innovation':fit_predict(np.c_[A,V])}
res={}; per={}
for name,pred in ps.items():
    e=np.where(pred==.5,.5,((pred>.5)!=Y).astype(float));res[name]={'error':float(e[te].mean()),'logloss':float(log_loss(Y[te],pred[te],labels=[0,1])),'brier':float(np.mean((pred[te]-Y[te])**2))};per[name]=e[cut:].reshape(-1,len(PAIRS)).mean(1)
for name in tasks[0][3]:
    score=np.concatenate([x[3][name] for x in tasks]);e=np.where(score==0,.5,((score>0)!=Y).astype(float));res[name]={'error':float(e[te].mean())};per[name]=e[cut:].reshape(-1,len(PAIRS)).mean(1)
# cluster paired uncertainty by whole task; percentile bootstrap descriptive, no multiplicity adjustment
brng=np.random.default_rng(577);ix=brng.integers(120,size=(5000,120)); comparisons={}
for name in ['A_only','generic_joint','direct_full','stack','rank_weighted']:
    delta=per['HRC_innovation']-per[name]; comparisons[name]={'delta_error':float(delta.mean()),'CI95':np.quantile(delta[ix].mean(1),[.025,.975]).tolist()}
print(json.dumps({'versions':[np.__version__,sklearn.__version__,scipy.__version__],'tasks':NTASK,'train':120,'test':120,'valid_test_pairs':int(te.sum()),'ties_excluded':int((~valid).sum()),'results':res,'comparisons':comparisons},indent=2))

import numpy as np
from sklearn.datasets import load_diabetes
from sklearn.linear_model import Ridge
from sklearn.preprocessing import SplineTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from itertools import combinations
import shap

# Exploratory fixed protocol: real outcomes, frozen model reports, finite holdout proxy target.
X,y=load_diabetes(return_X_y=True,scaled=False)
assert ((y>=0)&(y<=400)).all()
y=y/400
rng=np.random.default_rng(20261203)
idx=rng.permutation(len(y)); tr,te=idx[:260],idx[260:]; Xtr,Xte=X[tr],X[te]; yt,ye=y[tr],y[te]
mu=Xtr.mean(0); sd=Xtr.std(0); Xtr=(Xtr-mu)/sd; Xte=(Xte-mu)/sd
p=X.shape[1]; N=len(te)
lin=Ridge(alpha=10).fit(Xtr,yt)
spl=SplineTransformer(n_knots=4,degree=2,include_bias=False).fit(Xtr)
B=spl.transform(Xtr); gam=Ridge(alpha=10).fit(B,yt); k=B.shape[1]//p
rf=RandomForestRegressor(n_estimators=80,min_samples_leaf=8,random_state=1,n_jobs=1).fit(Xtr,yt)
phi=shap.TreeExplainer(rf).shap_values(Xtr)
reports=np.array([abs(lin.coef_),[np.std(B[:,j*k:(j+1)*k]@gam.coef_[j*k:(j+1)*k]) for j in range(p)],np.mean(abs(phi),axis=0)])
ranks=np.argsort(np.argsort(-reports,axis=1),axis=1)
initial=np.argsort(ranks.mean(axis=0),kind='stable')
# Fixed reduced auxiliary predictors, not a Bayes importance reference.
# Same family and training data for all features; base models not modified.
H=np.column_stack([np.clip(Ridge(alpha=10).fit(np.delete(Xtr,j,axis=1),yt).predict(np.delete(Xte,j,axis=1)),0,1) for j in range(p)])
loss=(ye[:,None]-H)**2
truth=np.argsort(-loss.mean(axis=0),kind='stable')
assert len(np.unique(loss.mean(axis=0)))==p
pos=np.argsort(truth)
def err(order):
    return sum(pos[a]>pos[b] for a,b in combinations(order,2))
pairs=list(combinations(initial,2))
# Pair orientation follows prior: test whether later item has higher loss.
a,b=np.array(pairs).T
D=loss[:,b]-loss[:,a]
# For fixed x and Y in [0,1], differences are affine in Y; endpoints suffice.
l0=H[:,b]**2-H[:,a]**2; l1=(1-H[:,b])**2-(1-H[:,a])**2
width=np.maximum(l0.max(0),l1.max(0))-np.minimum(l0.min(0),l1.min(0))
disagree=(ranks[:,b]<ranks[:,a]).mean(0)
w=1+4*disagree; w=w/w.sum()
alpha=.05

def correct(edges):
    order=list(initial); swaps=0
    while True:
        for i in range(p-1):
            if (order[i+1],order[i]) in edges:
                order[i],order[i+1]=order[i+1],order[i]; swaps+=1; break
        else: return order,swaps
        assert swaps<=p*(p-1)//2

print('N',N,'initial',initial.tolist(),'truth',truth.tolist(),'initial_err',err(initial),'raw_errors',[err(np.argsort(r)) for r in ranks]);print('ref_losses',loss.mean(0).tolist())
for n in (32,64,128,N):
    acc=np.zeros((3,5)); direct=[]
    for rep in range(200):
        rows=rng.choice(N,n,replace=False); est=D[rows].mean(0)
        direct.append(err(np.argsort(-loss[rows].mean(0),kind='stable')))
        for t,weights in enumerate((np.ones(len(a))/len(a),w,np.ones(len(a))/(2*len(a)))):
            rad=width*np.sqrt((1-(n-1)/N)*np.log(1/(alpha*weights))/(2*n)) if n<N else 0
            edges={(int(j),int(i)) for i,j,v,rr in zip(a,b,est,np.broadcast_to(rad,est.shape)) if v>rr}
            order,swaps=correct(edges)
            wrong=sum(pos[i]>pos[j] for i,j in edges)
            acc[t]+=[err(order),swaps,len(edges),wrong,err(order)>err(initial)]
    print('n',n,'direct err',np.mean(direct),'rows [err,swaps,certified,wrong,got_worse]',(acc/200).tolist())

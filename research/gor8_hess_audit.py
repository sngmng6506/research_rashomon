"""GOR-8 HESS supplement audit, no ground-truth rank claim.
Run OPENBLAS_NUM_THREADS=1 python research/gor8_hess_audit.py path/to/hess-23-3787-2019-supplement.zip
Requires numpy scipy scikit-learn; original public supplement not bundled.
"""
import io,zipfile,sys,hashlib
import numpy as np
from scipy.io import loadmat
from scipy.stats import kendalltau
from sklearn.linear_model import Ridge
from sklearn.metrics import r2_score
from sklearn.metrics.pairwise import euclidean_distances
with zipfile.ZipFile(sys.argv[1]) as z:
    with zipfile.ZipFile(io.BytesIO(z.read('Active Subspace Pilot.mlappinstall'))) as zz:
        raw=zz.read('fsroot/activeSubSpPilotData.mat')
a=loadmat(io.BytesIO(raw),simplify_cells=True); X=a['Rorg']; Y=a['obsMTRX']; labels=a['xlbl']; n,d=X.shape
print('mat sha256',hashlib.sha256(raw).hexdigest(), 'shapes',X.shape,Y.shape)
beh=(Y[:,4]>=.225)&(Y[:,4]<=.67)&(Y[:,1]>=.004)&(Y[:,0]<=.003)&(Y[:,2]<=.0015)&(Y[:,3]>=.00000075)
print('behavioral',beh.sum(), 'first500',beh[:500].sum(),'first10000',beh[:10000].sum())
for k in [499,500]:
    s=np.array([np.unique(np.floor(X[:k,j]*500)).size for j in range(d)])
    print('initial count 500 strata',k,s.min(),s.max())
i,j=np.triu_indices(d,1)
inc=np.concatenate([np.eye(d),np.eye(d),np.eye(d)[i]+np.eye(d)[j]],axis=0)
def design(x):
    t=2*x-1; l=np.sqrt(3)*t; q=np.sqrt(5)*(3*t*t-1)/2
    return np.column_stack([l,q,l[:,i]*l[:,j]])
F=design(X)
def fit(train,test):
    m=Y[train].mean(0); s=Y[train].std(0); z=(Y[train]-m)/s
    model=Ridge(alpha=10).fit(F[train],z)
    rank=model.coef_**2@inc
    pred=model.predict(F[test])*s+m
    return rank,r2_score(Y[test],pred,multioutput='raw_values')
def knn(train,k=10):
    A=X[train]; y=Y[train]; D=euclidean_distances(A,squared=True); out=[]
    for f in range(d):
        t=D-(A[:,f,None]-A[None,:,f])**2; np.fill_diagonal(t,np.inf)
        idx=np.argpartition(t,k-1,axis=1)[:,:k]
        out.append(np.mean((y-y[idx].mean(1))**2,axis=0))
    return np.array(out).T
rng=np.random.default_rng(6808); R=[]; S=[]; N=[]; LIN=[]
for _ in range(20):
    p=rng.permutation(500); tr1,tr2,te=p[:200],p[200:400],p[400:]; later=rng.choice(np.arange(500,n),200,replace=False)
    a1,r1=fit(tr1,te); a2,r2=fit(tr2,te); a3,r3=fit(later,te); k1=knn(tr1); k2=knn(tr2)
    def tau(a,b):return np.array([kendalltau(x,y).statistic for x,y in zip(a,b)])
    def top(a,b):return np.array([len(set(np.argsort(x)[-5:])&set(np.argsort(y)[-5:])) for x,y in zip(a,b)])
    lm1=Ridge(alpha=10).fit(F[tr1,:d],Y[tr1]); lm2=Ridge(alpha=10).fit(F[tr2,:d],Y[tr2]); lm3=Ridge(alpha=10).fit(F[later,:d],Y[later])
    l1,l2,l3=(m.coef_**2 for m in (lm1,lm2,lm3)); LIN.append([r2_score(Y[te],lm1.predict(F[te,:d]),multioutput='raw_values'),r2_score(Y[te],lm2.predict(F[te,:d]),multioutput='raw_values'),r2_score(Y[te],lm3.predict(F[te,:d]),multioutput='raw_values'),tau(l1,l2),tau(l1,l3),top(l1,l2),top(l1,l3)])
    R.append([r1,r2,r3]); S.append([tau(a1,a2),tau(a1,a3),tau(k1,k2),top(a1,a2),top(a1,a3),top(k1,k2)]); N.append([np.mean(np.sum(np.argsort(a1,axis=1)[:,-5:]>=22,axis=1)),np.mean([len(set(row)&set(range(22,27))) for row in np.argsort(a1,axis=1)[:,-5:]]),np.mean([len(set(row)&set(range(22,27))) for row in np.argsort(k1,axis=1)[:,-5:]])])
print('r2 mean per output firstA firstB later',np.round(np.mean(R,axis=0),3));print('rank stability per output (pce first-first, pce first-later, knn first-first, then top5)',np.round(np.mean(S,axis=0),3));print('overall',np.mean(R,axis=(0,2)),np.mean(S,axis=(0,2)),np.mean(N,axis=0))
print('linear aggregate',np.mean(LIN,axis=(0,2)))
for j in [0,1,4,5]:
    score,_=fit(np.arange(500),np.arange(500,1000)); k=knn(np.arange(500)); print('output',j,'PCE top',labels[np.argsort(score[j])[-5:][::-1]],'KNN top',labels[np.argsort(k[j])[-5:][::-1]])

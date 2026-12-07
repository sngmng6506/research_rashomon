import numpy as np
from sklearn.datasets import load_diabetes
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

def run(seed):
    X,y=load_diabetes(return_X_y=True)
    a,c,u,v=train_test_split(X,y,test_size=.35,random_state=seed)
    a=StandardScaler().fit_transform(a);u=(u-u.mean())/u.std()
    records=[]
    for mask in range(1024):
        ix=[j for j in range(10) if mask>>j&1]
        beta=np.zeros(10)
        if ix:beta[ix]=np.linalg.lstsq(a[:,ix],u,rcond=None)[0]
        records.append((np.mean((a@beta-u)**2),len(ix),beta**2))
    L=np.array([r[0] for r in records]);k=np.array([r[1] for r in records]);J=np.array([r[2] for r in records])
    P=np.array([not np.any((L<=l+1e-12)&(k<=s)&((L<l-1e-12)|(k<s))) for l,s in zip(L,k)])
    dif=J[:,:,None]-J[:,None,:]
    for frac in [.01,.05,.1]:
        R=L<=L.min()*(1+frac);F=P&R
        pr=dif[F].min(0)>1e-10
        false=pr&(dif[R].min(0)<-1e-10)
        print(seed,frac,R.sum(),F.sum(),pr.sum(),false.sum())
if __name__=="__main__":
    for seed in [201,202,203]:run(seed)

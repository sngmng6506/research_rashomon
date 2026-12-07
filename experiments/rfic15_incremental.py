import numpy as np, json
from sklearn.ensemble import HistGradientBoostingClassifier
from scipy.special import ndtr

# Fixed-design Gaussian sequence experiment. Deployment inputs independent standardized.
# Fit 6000 tasks; evaluate 3000 each ID and unseen correlation range. No tuning on test.
# Gate: >=2% Brier improvement of full summary + vote over full summary, both strata,
# and paired bootstrap upper bound <0 in both. This is a synthetic diagnostic.
def gen(seed,N,shift=False):
 rng=np.random.default_rng(seed); tau=.4
 rho=rng.uniform(-.85,.85,N) if not shift else rng.choice([-1,1],N)*rng.uniform(.86,.97,N)
 s=rng.uniform(.08,.35,N)
 C=np.zeros((N,2,2));C[:,0,0]=C[:,1,1]=s*s;C[:,0,1]=C[:,1,0]=rho*s*s
 L=np.linalg.cholesky(C);beta=rng.normal(0,tau,(N,2));z=beta+np.einsum('nij,nj->ni',L,rng.normal(size=(N,2)))
 y=(beta[:,0]**2>beta[:,1]**2).astype(int)
 # Uniform empirical risk ellipse with epsilon chosen as 4 sigma^2/n in design coordinates.
 g=rng.normal(size=(2048,2));g/=np.linalg.norm(g,axis=1)[:,None];g*=np.sqrt(rng.random(2048))[:,None]
 votes=[]
 for i in range(0,N,128):
  b=z[i:i+128,None,:]+2*np.einsum('nij,mj->nmi',L[i:i+128],g);votes.extend((b[:,:,0]**2>b[:,:,1]**2).mean(1))
 # Exact Gaussian posterior: equal marginal variances imply independent sum/difference.
 vp=s*s*(1+rho);vm=s*s*(1-rho);lp=tau*tau/(tau*tau+vp);lm=tau*tau/(tau*tau+vm)
 a=ndtr(lm*(z[:,0]-z[:,1])/np.sqrt(2*lm*vm));b=ndtr(lp*(z[:,0]+z[:,1])/np.sqrt(2*lp*vp));oracle=a*b+(1-a)*(1-b)
 # all inputs derived from same observed z,C; no extra model fits
 X=np.c_[z[:,0]**2-z[:,1]**2,z,s,rho,np.asarray(votes)]
 return X,y,oracle

def main():
 X,y,_=gen(1501,6000);models={};cols={'importance':[0],'marginal_se':[0,1,2,3],'full_covariance':[0,1,2,3,4],'marginal_plus_vote':[0,1,2,3,5],'full_plus_vote':[0,1,2,3,4,5]}
 for name,c in cols.items():models[name]=HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=15,l2_regularization=2,random_state=1).fit(X[:,c],y)
 out={}
 for shift,seed in [(False,1502),(True,1503)]:
  X,y,q=gen(seed,3000,shift);pred={name:models[name].predict_proba(X[:,c])[:,1] for name,c in cols.items()};pred['oracle']=q;pred['raw_vote']=X[:,5];pred['hard']=X[:,0]>0
  losses={name:(p-y)**2 for name,p in pred.items()};delta=losses['full_plus_vote']-losses['full_covariance'];rng=np.random.default_rng(seed+10);ci=np.quantile(delta[rng.integers(len(y),size=(2000,len(y)))].mean(1),[.025,.975]);out['OOD' if shift else 'ID']={'metrics':{name:{'brier':float(losses[name].mean()),'oracle_mse':float(np.mean((p-q)**2)),'accuracy':float(np.mean((p>.5)==y))} for name,p in pred.items()},'delta_ci':ci.tolist(),'relative_gain':float(-delta.mean()/losses['full_covariance'].mean())}
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()

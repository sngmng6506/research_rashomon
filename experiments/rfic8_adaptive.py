import numpy as np
from scipy.special import expit, logit
from scipy.optimize import minimize
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
D=1024; k=D//4; n=256; masks=np.arange(D); order=np.array([int(i).bit_count() for i in masks]); groups=[(masks&1!=0)&(masks&2==0),(masks&2!=0)&(masks&1==0)]
def fwht(a):
 a=a.copy(); h=1
 while h<D:
  v=a.reshape(-1,2*h); x=v[:,:h].copy(); y=v[:,h:].copy(); v[:,:h]=x+y; v[:,h:]=x-y; h*=2
 return a

def draws(seed,N):
 rng=np.random.default_rng(seed); g=rng.normal(size=(N,2)); h=rng.chisquare([k-1,k-1,D-2*k+2],size=(N,3)); s=np.sqrt((g*g).sum(1)+h.sum(1)); a=2*g[:,0]/s; b=-2*g[:,1]/s; c=(g[:,0]**2+h[:,0]-g[:,1]**2-h[:,1])/s**2; return np.r_[a,-b],np.r_[b,-a],np.r_[c,-c]
def prob(e,draw):
 x,y=np.maximum(e,0); a,b,c=draw; return np.mean(x-y+np.sqrt(x)*a+np.sqrt(y)*b+c>0)
P=draws(701,4096); Q=draws(702,32768)
def gen(seed,N,families):
 rng=np.random.default_rng(seed); rows=[]; targets=[]; names=[]
 for family in families:
  for _ in range(N):
   beta=np.zeros(D); gap=rng.uniform(-.08,.08); truth=np.array([.1+gap/2,.1-gap/2]); allowed=(order<=2) if family=='low' else ((order>=5) if family!='mid' else ((order>=3)&(order<=4))); count=32 if family=='dense' else (8 if family=='mid' else 3)
   for group,e in zip(groups,truth):
    ids=rng.choice(np.flatnonzero(group&allowed),count,replace=False); z=rng.normal(size=count); beta[ids]=z/np.linalg.norm(z)*np.sqrt(e)
   idx=rng.integers(D,size=n); y=fwht(beta)[idx]+rng.normal(0,.3,n)
   def stats(idx,y):
    s=fwht(np.bincount(idx,weights=y,minlength=D)); return s/len(y),(s*s-y@y)/(len(y)*(len(y)-1))
   co,u=stats(idx,y); co1,u1=stats(idx[:n//2],y[:n//2]); co2,u2=stats(idx[n//2:],y[n//2:]); sel=np.abs(co1)>2.5*np.sqrt(np.mean(y[:n//2]**2)/(n//2)); sel2=np.abs(co2)>2.5*np.sqrt(np.mean(y[n//2:]**2)/(n//2)); se2=np.mean(y*y)/n
   values=[u,u*(order<=2),(u2*sel+u1*sel2)/2,np.maximum(co*co-2*np.log(D)*se2,0)]
   es=np.array([[v[g].sum() for g in groups] for v in values]); ps=np.array([prob(e,P) for e in es])
   feats=np.r_[ps,es.ravel(),[u[order==j].sum() for j in range(1,11)],np.mean(y*y),np.max(np.abs(co[1:])),np.sum(sel),np.sum(sel2)]
   rows.append(feats); targets.append(prob(truth,Q)); names.append(family)
 return np.array(rows),np.array(targets),np.array(names)
def report(p,q):
 p=np.clip(p,1e-6,1-1e-6); loss=-(q*np.log(p)+(1-q)*np.log1p(-p)); bins=np.minimum((p*10).astype(int),9); ece=sum(np.mean(bins==i)*abs(np.mean(p[bins==i]-q[bins==i])) for i in np.unique(bins)); return [round(float(v),5) for v in [np.sqrt(np.mean((p-q)**2)),np.mean(loss),ece]]
def main():
 tr,t,_=gen(8101,300,['low','sparse','dense']); ca,c,_=gen(8102,150,['low','sparse','dense']); te,q,f=gen(8103,200,['low','sparse','dense','mid'])
 def obj(w):return np.mean((tr[:,:4]@w-t)**2)
 w=minimize(obj,np.ones(4)/4,bounds=[(0,1)]*4,constraints={'type':'eq','fun':lambda w:w.sum()-1},method='SLSQP',options={'ftol':1e-12}).x
 def calfit(p):
  x=logit(np.clip(p,1e-4,1-1e-4)); return minimize(lambda ab:np.mean(np.logaddexp(0,ab[0]+ab[1]*x)-c*(ab[0]+ab[1]*x)),[0,1],method='BFGS').x
 ab=calfit(ca[:,0]); pred={'neutral':np.full(len(q),.5),'full':te[:,0],'low':te[:,1],'crossfit_sparse':te[:,2],'soft_threshold':te[:,3],'uniform_pool':te[:,:4].mean(1),'convex_pool':te[:,:4]@w,'full_logistic':expit(ab[0]+ab[1]*logit(np.clip(te[:,0],1e-4,1-1e-4)))}
 for name,model in [('ridge',make_pipeline(StandardScaler(),Ridge(alpha=20))),('boosted',HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=8,l2_regularization=2,random_state=8))]:
  model.fit(tr,t); pred[name]=np.clip(model.predict(te),0,1)
 print('weights',w,'logistic',ab)
 for label,mask in [('ID',f!='mid'),('low',f=='low'),('sparse',f=='sparse'),('dense',f=='dense'),('OOD_mid',f=='mid')]:
  print(label,{m:report(p[mask],q[mask]) for m,p in pred.items()})
if __name__=='__main__':main()

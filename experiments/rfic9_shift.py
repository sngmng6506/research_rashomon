import numpy as np
from scipy.special import expit,logit
from scipy.optimize import minimize_scalar
D=1024;k=256;masks=np.arange(D);order=np.array([int(i).bit_count() for i in masks]);groups=[(masks&1!=0)&(masks&2==0),(masks&2!=0)&(masks&1==0)]
w=np.array([.21099142,.12656567,.37782563,.28461728])
def fwht(a):
 a=a.copy(); h=1
 while h<D:
  v=a.reshape(-1,2*h);x=v[:,:h].copy();y=v[:,h:].copy();v[:,:h]=x+y;v[:,h:]=x-y;h*=2
 return a
def draws(seed,N):
 rng=np.random.default_rng(seed);g=rng.normal(size=(N,2));h=rng.chisquare([k-1,k-1,D-2*k+2],size=(N,3));s=np.sqrt((g*g).sum(1)+h.sum(1));a=2*g[:,0]/s;b=-2*g[:,1]/s;c=(g[:,0]**2+h[:,0]-g[:,1]**2-h[:,1])/s**2;return np.r_[a,-b],np.r_[b,-a],np.r_[c,-c]
P=draws(901,4096);Q=draws(902,32768)
def prob(e,r,draw):
 x,y=np.maximum(e,0);a,b,c=draw;return np.mean(x-y+r*(np.sqrt(x)*a+np.sqrt(y)*b)+r*r*c>0)
def gen(seed,N,n=256,sigma=.3,r=1,total=.2):
 rng=np.random.default_rng(seed);out=[]
 for j in range(N):
  family=j%3;allowed=order<=2 if family==0 else order>=5;count=32 if family==2 else 3;gap=rng.uniform(-.4,.4)*total;truth=np.array([(total+gap)/2,(total-gap)/2]);beta=np.zeros(D)
  for group,e in zip(groups,truth):
   ids=rng.choice(np.flatnonzero(group&allowed),count,replace=False);z=rng.normal(size=count);beta[ids]=z/np.linalg.norm(z)*np.sqrt(e)
  idx=rng.integers(D,size=n);y=fwht(beta)[idx]+rng.normal(0,sigma,n)
  def stats(idx,y):
   s=fwht(np.bincount(idx,weights=y,minlength=D));return s/len(y),(s*s-y@y)/(len(y)*(len(y)-1))
  co,u=stats(idx,y);co1,u1=stats(idx[:n//2],y[:n//2]);co2,u2=stats(idx[n//2:],y[n//2:]);sel=np.abs(co1)>2.5*np.sqrt(np.mean(y[:n//2]**2)/(n//2));sel2=np.abs(co2)>2.5*np.sqrt(np.mean(y[n//2:]**2)/(n//2));vs=[u,u*(order<=2),(u2*sel+u1*sel2)/2,np.maximum(co*co-2*np.log(D)*np.mean(y*y)/n,0)];es=np.array([[v[g].sum() for g in groups] for v in vs]);ps=np.array([prob(e,r,P) for e in es]);q=prob(truth,r,Q);out.append([ps@w,ps.mean(),q,rng.binomial(1,q)])
 return np.array(out)
def transform(p,t):return expit(t*logit(np.clip(p,1e-6,1-1e-6)))
def ce(p,q):p=np.clip(p,1e-6,1-1e-6);return -(q*np.log(p)+(1-q)*np.log1p(-p))
def metrics(p,q,z):
 bins=np.minimum((p*10).astype(int),9);ece=sum(np.mean(bins==i)*abs(np.mean(p[bins==i]-q[bins==i])) for i in np.unique(bins));return [float(x) for x in [np.sqrt(np.mean((p-q)**2)),np.mean(ce(p,q)),ece,np.mean((p-z)**2)]]
def main():
 import json
 cal=gen(9100,450);t=minimize_scalar(lambda t:ce(transform(cal[:,0],t),cal[:,2]).mean(),bounds=(0,5),method='bounded').x
 specs={'ID':{},'n64':{'n':64},'n1024':{'n':1024},'noise0.9':{'sigma':.9},'radius0.25':{'r':.25},'radius2':{'r':2},'signal0.05':{'total':.05},'signal0.8':{'total':.8}}
 results={'temperature_inverse':float(t),'metrics':['rmse','soft_ce','soft_ece','binary_brier'],'conditions':{}}
 for i,(name,kw) in enumerate(specs.items()):
  a=gen(9200+i,300,**kw);p,u,q,z=a.T;c=transform(p,t);diff=ce(c,q)-ce(p,q);rng=np.random.default_rng(9300+i);boot=diff[rng.integers(len(diff),size=(2000,len(diff)))].mean(1);results['conditions'][name]={'pool':metrics(p,q,z),'uniform':metrics(u,q,z),'calibrated':metrics(c,q,z),'ce_delta_ci':np.quantile(boot,[.025,.975]).tolist()}
 print(json.dumps(results,indent=2))
if __name__=='__main__':main()

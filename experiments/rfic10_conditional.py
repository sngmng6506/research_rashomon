import numpy as np,json
from scipy.special import expit,logit
from scipy.optimize import minimize,minimize_scalar
D=1024;k=256; masks=np.arange(D); order=np.array([int(i).bit_count() for i in masks]); groups=[(masks&1!=0)&(masks&2==0),(masks&2!=0)&(masks&1==0)]; w=np.array([.21099142,.12656567,.37782563,.28461728])
def fwht(a):
 a=a.copy();h=1
 while h<D:
  v=a.reshape(-1,2*h);x=v[:,:h].copy();y=v[:,h:].copy();v[:,:h]=x+y;v[:,h:]=x-y;h*=2
 return a
def draws(seed,N):
 rng=np.random.default_rng(seed);g=rng.normal(size=(N,2));h=rng.chisquare([k-1,k-1,D-2*k+2],size=(N,3));s=np.sqrt((g*g).sum(1)+h.sum(1));a=2*g[:,0]/s;b=-2*g[:,1]/s;c=(g[:,0]**2+h[:,0]-g[:,1]**2-h[:,1])/s**2;return np.r_[a,-b],np.r_[b,-a],np.r_[c,-c]
P=draws(10001,2048);Q=draws(10002,16384)
def prob(e,r,draw):
 x,y=np.maximum(e,0);a,b,c=draw;return np.mean(x-y+r*(np.sqrt(x)*a+np.sqrt(y)*b)+r*r*c>0)
def gen(seed,N,shift):
 rng=np.random.default_rng(seed);out=[]
 for j in range(N):
  if shift=='train': n=int(rng.choice([64,256,1024]));sig=rng.choice([.15,.3,.9]);r=rng.choice([.25,1,2]);total=rng.choice([.05,.2,.8]);family=int(rng.integers(3))
  elif shift=='interp': n=int(rng.choice([128,512]));sig=rng.choice([.2,.6]);r=rng.choice([.5,1.5]);total=rng.choice([.1,.4]);family=int(rng.integers(3))
  elif shift=='family': n=int(rng.choice([128,512]));sig=rng.choice([.2,.6]);r=rng.choice([.5,1.5]);total=rng.choice([.1,.4]);family=3
  else: n=int(rng.choice([32,2048]));sig=rng.choice([.1,1.2]);r=rng.choice([.125,3]);total=rng.choice([.025,1.2]);family=int(rng.integers(4))
  allowed=order<=2 if family==0 else ((order>=3)&(order<=4) if family==3 else order>=5);count=32 if family==2 else (8 if family==3 else 3);gap=rng.uniform(-.4,.4)*total;truth=np.array([(total+gap)/2,(total-gap)/2]);beta=np.zeros(D)
  for group,e in zip(groups,truth):
   ids=rng.choice(np.flatnonzero(group&allowed),count,replace=False);z=rng.normal(size=count);beta[ids]=z/np.linalg.norm(z)*np.sqrt(e)
  idx=rng.integers(D,size=n);y=fwht(beta)[idx]+rng.normal(0,sig,n)
  def stats(idx,y):
   s=fwht(np.bincount(idx,weights=y,minlength=D));return s/len(y),(s*s-y@y)/(len(y)*(len(y)-1))
  co,u=stats(idx,y);co1,u1=stats(idx[:n//2],y[:n//2]);co2,u2=stats(idx[n//2:],y[n//2:]);sel=np.abs(co1)>2.5*np.sqrt(np.mean(y[:n//2]**2)/(n//2));sel2=np.abs(co2)>2.5*np.sqrt(np.mean(y[n//2:]**2)/(n//2));vs=[u,u*(order<=2),(u2*sel+u1*sel2)/2,np.maximum(co*co-2*np.log(D)*np.mean(y*y)/n,0)];es=np.array([[v[g].sum() for g in groups] for v in vs]);ps=np.array([prob(e,r,P) for e in es]);q=prob(truth,r,Q);out.append([ps@w,ps.mean(),q,np.log(n/256),np.log(r),np.log(np.var(y)+1e-8),np.std(ps)])
 return np.array(out)
def ce(p,q):p=np.clip(p,1e-6,1-1e-6);return -(q*np.log(p)+(1-q)*np.log1p(-p))
def transform(p,a):return expit(logit(np.clip(p,1e-6,1-1e-6))*a)
def main():
 cal=gen(10100,1200,'train');p,u,q=cal[:,:3].T;mu=cal[:,3:].mean(0);sd=cal[:,3:].std(0);Z=np.c_[np.ones(len(cal)),(cal[:,3:]-mu)/sd];a=minimize_scalar(lambda a:ce(transform(p,a),q).mean(),bounds=(.05,5),method='bounded').x
 def alpha(Z,b):return np.exp(np.clip(Z@b,-3,3))
 fit=minimize(lambda b:ce(transform(p,alpha(Z,b)),q).mean()+.005*np.sum(b[1:]**2),np.r_[np.log(a),np.zeros(4)],method='BFGS');b=fit.x
 res={'fixed_inverse_T':a,'conditional_coefficients':b.tolist(),'optimizer_success':bool(fit.success),'gate':'mean soft CE improvement >= 2% vs fixed, paired CI upper <0, no stratum deterioration > .01','conditions':{}}
 all_d=[];all_f=[]
 for i,name in enumerate(['train','interp','family','extra']):
  t=gen(10200+i,400,name);p,u,q=t[:,:3].T;z=np.c_[np.ones(len(t)),(t[:,3:]-mu)/sd];pred={'raw':p,'uniform':u,'fixed':transform(p,a),'conditional':transform(p,alpha(z,b))};m={key:{'rmse':float(np.sqrt(np.mean((v-q)**2))),'ce':float(ce(v,q).mean())} for key,v in pred.items()};delta=ce(pred['conditional'],q)-ce(pred['fixed'],q);rng=np.random.default_rng(10300+i);ci=np.quantile(delta[rng.integers(len(delta),size=(2000,len(delta)))].mean(1),[.025,.975]);res['conditions'][name]={'metrics':m,'delta_ci':ci.tolist()};all_d.append(delta);all_f.append(ce(pred['fixed'],q))
 delta=np.concatenate(all_d);base=np.concatenate(all_f);rng=np.random.default_rng(10400);boot=np.mean([a[rng.integers(len(a),size=(2000,len(a)))].mean(1) for a in all_d],axis=0);res['aggregate']={'relative_improvement':float(-delta.mean()/base.mean()),'delta':float(delta.mean()),'ci':np.quantile(boot,[.025,.975]).tolist()};print(json.dumps(res,indent=2))
if __name__=='__main__':main()

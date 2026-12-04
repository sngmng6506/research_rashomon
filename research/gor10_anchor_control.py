"""GOR-10 exploratory anchor screening.
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python research/gor10_anchor_control.py
Reproduces four completed conditions. 512-dimensional attempt timed out and excluded.
"""
import numpy as np,time,json
from scipy.special import eval_legendre
from sklearn.ensemble import ExtraTreesRegressor
from threadpoolctl import threadpool_limits
threadpool_limits(1)
rng=np.random.default_rng(7010); weights=np.array([1,.73,.51,.29]); a=7.; b=.1
J=np.array([.5*(1+2*b*np.pi**4/5+b*b*np.pi**8/9),a*a/8,.5*b*b*np.pi**8*(1/9-1/25)])
ylo=-weights.sum()*(1+b*np.pi**4); yhi=weights.sum()*(a+1+b*np.pi**4)
def metrics(s,j,active):
 i,k=np.triu_indices(len(j),1); nz=j[i]!=j[k]; dif=np.sign(s[i]-s[k]); true=np.sign(j[i]-j[k]); z=s[active,None]-s[None,j==0]
 return [np.mean((dif[nz]==true[nz])+.5*(dif[nz]==0)),len(set(np.argsort(-s)[:5])&set(np.argsort(-j)[:5]))/5,np.mean((z>0)+.5*(z==0))]
def basis(x):return np.stack([np.sqrt(2*k+1)*eval_legendre(k,2*x-1) for k in range(1,5)],axis=2).reshape(len(x),-1)
def eb(x,w,t):return np.sqrt(2*x.var(0,ddof=1)*t/len(x))+7*w*t/(3*(len(x)-1))
def select(F,z,V,y,center,d,anchors=None,K=32):
 m=len(z); v=F.T@z/m; ids=np.arange(4*d); f=ids//4; rows=ids if anchors is None else (4*anchors[:,None]+np.arange(4)).ravel(); mat=(F[:,rows].T*z)@F/m; ok=f[rows,None]!=f[None,:]
 if anchors is None:ok &= rows[:,None]<ids[None,:]
 else:ok &= (~np.isin(f[None,:],anchors)) | (rows[:,None]<ids[None,:])
 r,c=np.where(ok); allv=np.r_[v,mat[r,c]]; ii=np.r_[ids,rows[r]]; jj=np.r_[np.full(len(ids),-1),c]; ix=np.argsort(-np.abs(allv),kind='stable')[:K]; ii=ii[ix]; jj=jj[ix]; coeff=allv[ix]; pair=jj>=0
 A=V[:,ii].copy(); A[:,pair]*=V[:,jj[pair]]; raw=y[:,None]*A; vh=raw.mean(0); score=np.zeros(d); e=coeff*vh; np.add.at(score,ii//4,e);np.add.at(score,jj[pair]//4,e[pair])
 B=max(abs(ylo-center),abs(yhi-center)); cap=np.sqrt(2*(ii%4+1)+1);cap[pair]*=np.sqrt(2*(jj[pair]%4+1)+1); h=eb(raw,2*B*cap,np.log(8*K/.05)); low=np.maximum(0,np.abs(vh)-h)**2
 l=np.zeros(d);np.add.at(l,ii//4,low);np.add.at(l,jj[pair]//4,low[pair]); M=(y*y).mean()+eb(y*y,B*B,np.log(4/.05)); R=max(0,M-low.sum());cert=l[:,None]-l[None,:]>R
 return score,cert,len(allv),int(pair.sum())
if __name__=='__main__':
 records=[]
 for d,n in [(32,2048),(32,8192),(128,2048),(128,8192)]:
  for rep in range(5):
   ids=rng.permutation(d)[:12].reshape(4,3); truth=np.zeros(d);truth[ids.ravel()]=(weights[:,None]**2*J).ravel();active=ids[:,2]; X=rng.random((n,d));Z=(2*X[:,ids]-1)*np.pi;Y=(np.sin(Z[:,:,0])+a*np.sin(Z[:,:,1])**2+b*Z[:,:,2]**4*np.sin(Z[:,:,0]))@weights
   t=time.perf_counter(); F=basis(X); bt=time.perf_counter()-t;m=n//2;center=Y[:m].mean();z=Y[:m]-center;y=Y[m:]-center
   def log(name,s,sec,cert=None,candidates=0,pairs=0):
    acc,top,inter=metrics(s,truth,active);count=0 if cert is None else cert.sum();wrong=0 if cert is None else (cert&(truth[:,None]<=truth[None,:])).sum();records.append(dict(d=d,n=n,rep=rep,method=name,acc=float(acc),top=float(top),inter=float(inter),sec=float(sec),cert=int(count),wrong=int(wrong),candidates=int(candidates),pairs=int(pairs)))
   t=time.perf_counter();u=F.T@(Y-Y.mean())/n;log('additive4',(u.reshape(d,4)**2).sum(1),bt+time.perf_counter()-t)
   t=time.perf_counter();u=F.T@((Y-Y.mean())**2)/n;log('second_moment',(u.reshape(d,4)**2).sum(1),bt+time.perf_counter()-t)
   t=time.perf_counter();v=F[:m].T@z/m;anc=np.argsort(-(v.reshape(d,4)**2).sum(1))[:8];s,c,k,p=select(F[:m],z,F[m:],y,center,d,anc);log('anchor8',s,bt+time.perf_counter()-t,c,k,p)
   t=time.perf_counter();s,c,k,p=select(F[:m],z,F[m:],y,center,d);log('dense',s,bt+time.perf_counter()-t,c,k,p)
   t=time.perf_counter();model=ExtraTreesRegressor(n_estimators=16,min_samples_leaf=3,max_features=1.,random_state=701000+rep,n_jobs=1).fit(X,Y);rr=np.random.default_rng(701000+rep);U=rr.random((128,d));V=rr.random((128,d));pred=model.predict(U);s=[]
   for i in range(d):
    C=U.copy();C[:,i]=V[:,i];s.append(np.mean((pred-model.predict(C))**2)/2)
   log('trees',np.array(s),time.perf_counter()-t)
  for method in ('additive4','second_moment','anchor8','dense','trees'):
   r=[x for x in records if x['d']==d and x['n']==n and x['method']==method];print(d,n,method,{k:round(float(np.mean([x[k] for x in r])),5) for k in ['acc','top','inter','sec','cert','wrong','candidates','pairs']},flush=True)
 with open('gor10_results.json','w') as f:json.dump(records,f,indent=2)

import numpy as np
from scipy.linalg import hadamard

def main():
 rng=np.random.default_rng(71207); d=10; D=2**d; n=256; k=D//4; r=1.; R=100
 masks=np.arange(D); order=np.array([int(x).bit_count() for x in masks]); plus=(masks&1!=0)&(masks&2==0); minus=(masks&2!=0)&(masks&1==0)
 H=hadamard(D,dtype=np.int8); methods=['full_unbiased','order2_unbiased','threshold_split','neutral']; results={}
 g=rng.normal(size=(20000,2)); h=rng.chisquare([k-1,k-1,D-2*k+2],size=(20000,3)); s=np.sqrt((g*g).sum(1)+h.sum(1)); a=2*r*g[:,0]/s; b=-2*r*g[:,1]/s; c=r*r*(g[:,0]**2+h[:,0]-g[:,1]**2-h[:,1])/s**2
 def prob(e):
  A,B=np.sqrt(np.maximum(e,0)); return np.mean(e.clip(0)[0]-e.clip(0)[1]+A*a+B*b+c>0)
 for family in ['low','high_sparse','high_dense']:
  scores={m:[] for m in methods}
  for rep in range(R):
   beta=np.zeros(D)
   allowed=(order<=2) if family=='low' else (order>=5)
   count=32 if family=='high_dense' else 3
   gap=rng.uniform(-.08,.08); truth=np.array([.1+gap/2,.1-gap/2])
   for group,energy in zip([plus,minus],truth):
    ids=rng.choice(np.flatnonzero(group&allowed),count,replace=False); z=rng.normal(size=count); beta[ids]=z/np.linalg.norm(z)*np.sqrt(energy)
   idx=rng.integers(D,size=n); y=H[idx]@beta+rng.normal(0,.3,n); F=H[idx].astype(float); z=y[:,None]*F; u=(z.sum(0)**2-(y@y))/(n*(n-1))
   e1=z[:n//2].mean(0); zz=z[n//2:]; u2=(zz.sum(0)**2-(y[n//2:]@y[n//2:]))/((n//2)*(n//2-1)); sel=np.abs(e1)>2.5*np.sqrt(np.mean(y[:n//2]**2)/(n//2))
   for m,values in [('full_unbiased',u),('order2_unbiased',u*(order<=2)),('threshold_split',u2*sel),('neutral',np.zeros(D))]:
    e=np.array([values[plus].sum(),values[minus].sum()]); scores[m].append([*(e-truth),prob(e)-prob(truth)])
  results[family]={m:np.sqrt(np.mean(np.array(v)**2,axis=0)).round(5).tolist() for m,v in scores.items()}
 print(results)
if __name__=='__main__':main()

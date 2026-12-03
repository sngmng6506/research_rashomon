import itertools as it
import numpy as np
from threadpoolctl import threadpool_limits
P=6
S=[s for d in range(1,5) for s in it.combinations(range(P),d)]
D=np.array([len(s) for s in S]); I=np.array([[j in s for s in S] for j in range(P)])
X=np.array(list(it.product([-1.,1.],repeat=P)))
B=np.column_stack([X[:,s].prod(1) for s in S]); M=1.05
LEVELS=(2,3,4); NS=(256,2048,16384); REPS=120
# simultaneous 5 one-sided bounds per level; fixed n considered separately
T=np.log(2*5*len(LEVELS)/.05)
def rad(v,w):
 n=len(v);return np.sqrt(2*v.var(ddof=1)*T/n)+7*w*T/(3*(n-1))
def width(a,b,c):
 # range over all sign-cube states and |Y|<=M of aY^2+bY+c
 vals=[a*M*M+b*M+c,a*M*M-b*M+c]
 if a!=0:
  y=np.clip(-b/(2*a),-M,M);vals.append(a*y*y+b*y+c)
 return float(np.max(vals)-np.min(vals))
def interval(g,idx,y):
 h0=B@(g*(~I[0]));h1=B@(g*(~I[1]));f=B@g
 l_b=2*(h1-h0);l_c=h0*h0-h1*h1
 L=l_b[idx]*y+l_c[idx];R=(y-f[idx])**2
 wl=width(0,l_b,l_c);wr=width(1,-2*f,f*f)
 wlmr=width(-1,l_b+2*f,l_c-f*f);wlpr=width(1,l_b-2*f,l_c+f*f)
 rl,rr=rad(L,wl),rad(R,wr)
 joint=(np.mean(L-R)-rad(L-R,wlmr),np.mean(L+R)+rad(L+R,wlpr))
 separate=(np.mean(L)-rl-np.mean(R)-rr,np.mean(L)+rl+np.mean(R)+rr)
 return joint,separate,float(L.mean())
def sign(lo,hi):return 1 if lo>0 else (-1 if hi<0 else 0)
def main():
 assert np.array_equal(B.T@B,64*np.eye(len(S)))
 rng=np.random.default_rng(61414)
 stats={}; checks=0
 for d in (2,3,4):
  for rep in range(REPS):
   c=np.zeros(len(S));c[:P]=[.20,.10,.08,.06,.04,.02]
   target=rng.integers(2);ctx=tuple(sorted(rng.choice(np.arange(2,P),size=d-1,replace=False)))
   c[S.index(tuple(sorted((target,)+ctx)))]=.45*rng.choice([-1.,1.]);c[S.index((0,1))]+=.05
   m=B@c; delta=float((I[0].astype(float)-I[1])@(c*c));assert max(abs(m))<=1.;checks+=1
   # Independent training, fixed ridge penalty; no tuning on validation.
   train=rng.integers(64,size=1024);yt=m[train]+.05*rng.choice([-1.,1.],size=len(train));gs=[]
   for k in LEVELS:
    a=B[train][:,D<=k];g=np.zeros(len(S));g[D<=k]=np.linalg.solve(a.T@a+np.eye(a.shape[1]),a.T@yt)
    # exact population interval bias check, averaging over known generator only in evaluator
    h0=B@(g*(~I[0]));h1=B@(g*(~I[1]));f=B@g
    popL=np.mean((m-h0)**2-(m-h1)**2);popR=np.mean((m-f)**2)+.05**2
    assert abs(delta-popL)<=popR+1e-12;checks+=1
    gs.append(g)
   idx=rng.integers(64,size=max(NS));y=m[idx]+.05*rng.choice([-1.,1.],size=len(idx))
   for n in NS:
    v=[interval(g,idx[:n],y[:n]) for g in gs]
    key=(d,n);st=stats.setdefault(key,np.zeros((7,5)))
    # cols cert, wrong sign, coverage failures, net correction (initial X0>X1), interval width
    for j in range(3):
     for method in range(2):
      lo,hi=v[j][method];s=sign(lo,hi);row=st[3*method+j];row += [s!=0,s!=0 and s!=np.sign(delta),not lo<=delta<=hi,(s<0)*(1 if delta<0 else -1),hi-lo]
    # adaptive earliest certified joint interval; if none stop abstain at max degree
    j=next((j for j in range(3) if sign(*v[j][0])),2);lo,hi=v[j][0];s=sign(lo,hi)
    st[6]+=[s!=0,s!=0 and s!=np.sign(delta),not lo<=delta<=hi,(s<0)*(1 if delta<0 else -1),int(np.sum(D<=LEVELS[j]))]
 for (d,n),st in sorted(stats.items()):
  print(d,n,'rows joint2/3/4 separate2/3/4 adaptive',np.round(st,4).tolist())
 print('checks',checks)
if __name__=='__main__':
 with threadpool_limits(limits=1):main()

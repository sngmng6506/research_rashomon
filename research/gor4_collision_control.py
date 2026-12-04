"""GOR-4 exploratory control: run OPENBLAS_NUM_THREADS=1 python research/gor4_collision_control.py
All 2*n iid labels charged to each method; known independent fair binary design.
Outputs by method: non-tied sign accuracy, certified pairs, wrong pairs, mean
per-score statistical radius (old method additionally has global residual radius).
"""
import numpy as np
rng=np.random.default_rng(6404)
DELTA=.05

def eb(x,width,t):
    return np.sqrt(2*x.var(axis=0,ddof=1)*t/len(x))+7*width*t/(3*(len(x)-1))

def xmat(x,d):
    return 1.-2.*((x[:,None]>>np.arange(d))&1)

def corr(A,B,ra,rb,d,bound,delta):
    m=len(A); M=1<<d
    keys, inv=np.unique(A,return_inverse=True)
    sums=np.bincount(inv,weights=ra)*M/m
    c=[]; h=[]
    for i in range(d):
        flip=B^(1<<i)
        ix=np.searchsorted(keys,flip)
        ix=np.minimum(ix,len(keys)-1)
        v=rb*np.where(keys[ix]==flip,sums[ix],0.)
        c.append(v.mean())
        h.append(bound**2*np.sqrt(2*np.log(4*d/delta)/m)+eb(v,2*bound*np.max(np.abs(sums)),np.log(8*d/delta)))
    return np.array(c),np.array(h)

def summarize(score,h,truth,extra=0):
    diff=score[:,None]-score[None,:]; td=truth[:,None]-truth[None,:]
    mask=diff>h[:,None]+h[None,:]+extra
    return [np.mean(np.sign(diff[td!=0])==np.sign(td[td!=0])),mask.sum(),(mask&(td<=0)).sum(),h.mean()]

def run(d,n,reps=12):
    res=[]
    for _ in range(reps):
        a=np.zeros(d);a[rng.choice(d,3,replace=False)]=[.65,.35,.2]
        truth=a*a+.8**2; L=2.15
        def sample(k):
            x=rng.integers(0,1<<d,k); X=xmat(x,d)
            y=X@a+.8*X.prod(axis=1)+.15*rng.choice([-1.,1.],k)
            return x,X,y
        p,XP,yp=sample(n); x,X,y=sample(n)
        coef=XP.T@yp/n; G=np.abs(coef).sum(); B=L+G; q=X*coef; e=y-q.sum(axis=1)
        z=2*e[:,None]*q; center=coef**2+z.mean(axis=0)
        h=eb(z,4*B*np.abs(coef),np.log(8*d/DELTA)); R=(e*e).mean()+eb(e*e,B**2,np.log(4/DELTA))
        old=summarize(center,h,truth,R)
        h2=eb(z,4*B*np.abs(coef),np.log(16*d/DELTA)); m=n//2
        c,hc=corr(x[:m],x[m:],e[:m],e[m:],d,B,DELTA/2)
        corrected=summarize(center-c/2,h2+hc/2,truth)
        cd,hd=corr(p,x,yp,y,d,L,DELTA)
        direct=summarize(-cd/2,hd/2,truth)
        res.append([old,corrected,direct])
    arr=np.array(res);print(d,n,'mean acc,count,wrong,radius',arr.mean(axis=0),'totals',arr[:,:,1:3].sum(axis=0),flush=True)

if __name__=='__main__':
    for d,n in [(8,8192),(12,8192),(12,65536),(20,65536)]:run(d,n)

import itertools as it
import numpy as np
from threadpoolctl import threadpool_limits

X=np.array(list(it.product([-1.,1.],repeat=4)))
S=[s for d in (1,2) for s in it.combinations(range(4),d)]
B=np.column_stack([np.ones(len(X))]+[X[:,s].prod(1) for s in S])
C=[]; PLUS=[]; MINUS=[]
for i in (0,1):
    _,c=np.unique(np.delete(X,i,axis=1),axis=0,return_inverse=True); C.append(c)
    PLUS.append(np.array([np.flatnonzero((c==k)&(X[:,i]==1))[0] for k in range(8)]))
    MINUS.append(np.array([np.flatnonzero((c==k)&(X[:,i]==-1))[0] for k in range(8)]))
M=1.; delta=.05/50; t=np.log(2/delta)

def radius(v,w):
    n=len(v); return np.sqrt(2*np.var(v,ddof=1)*t/n)+7*w*t/(3*(n-1))

def width(a,b,c):
    v=[a*M*M+b*M+c,a*M*M-b*M+c]
    if a:
        y=np.clip(-b/(2*a),-M,M);v.append(a*y*y+b*y+c)
    return max(np.max(z) for z in v)-min(np.min(z) for z in v)

def cells(i,idx,v,default):
    n=np.bincount(C[i][idx],minlength=8);s=np.bincount(C[i][idx],weights=v,minlength=8)
    return np.divide(s,n,out=np.full(8,default,dtype=float),where=n>0),n

def envelope(i,idx,values,center,lo,hi):
    avg,n=cells(i,idx,values,(lo+hi)/2)
    r=(hi-lo)*np.sqrt(t/(2*np.maximum(n,1)))
    l=np.where(n,np.maximum(lo,avg-r),lo);u=np.where(n,np.minimum(hi,avg+r),hi)
    return np.maximum((center-l)**2,(center-u)**2)

def upper(env,idx,i):
    v=env[C[i][idx]];return np.mean(v)+radius(v,np.ptp(env))

def joint(f,h,idx,y):
    a,b=h; lb=2*(b-a);lc=a*a-b*b;L=lb[idx]*y+lc[idx];R=(y-f[idx])**2
    lo=np.mean(L-R)-radius(L-R,width(-1,lb+2*f,lc-f*f))
    hi=np.mean(L+R)+radius(L+R,width(1,lb-2*f,lc+f*f))
    ur=np.mean(R)+radius(R,width(1,-2*f,f*f))
    return lo,hi,ur

def direct(h,idx,y,bounds):
    a,b=h;lb=2*(b-a);lc=a*a-b*b;L=lb[idx]*y+lc[idx];r=radius(L,width(0,lb,lc))
    return np.mean(L)-r-bounds[0],np.mean(L)+r+bounds[1]

def project(f,prob,i):
    return (prob*f[PLUS[i]]+(1-prob)*f[MINUS[i]])[C[i]]

def main():
    rng=np.random.default_rng(61515); reps=120; stats={};checks=0
    # X0 and X2 correlated, X1 and X3 independent; distribution unknown to estimators.
    m=.5*X[:,0]+.3*X[:,1]+.08*X[:,2]*X[:,3]
    assert np.max(abs(m))+.03<=M
    for rho in (0.,.6,.95):
        p=(1+rho*X[:,0]*X[:,2])/16
        cond=[p[PLUS[i]]/(p[PLUS[i]]+p[MINUS[i]]) for i in (0,1)]
        mi=[project(m,cond[i],i) for i in (0,1)]
        truth=float(p@((m-mi[0])**2-(m-mi[1])**2));assert np.isclose(truth,.25*(1-rho*rho)-.09)
        for rep in range(reps):
            tr=rng.choice(16,512,p=p);y=m[tr]+.03*rng.choice([-1.,1.],512)
            f=B@np.linalg.solve(B[tr].T@B[tr]+np.eye(B.shape[1]),B[tr].T@y)
            ph=[cells(i,tr,(X[tr,i]+1)/2,.5)[0] for i in (0,1)]
            hd=[cells(i,tr,y,0.)[0] for i in (0,1)]
            h=[project(f,ph[i],i) for i in (0,1)]
            oracle=[project(f,cond[i],i) for i in (0,1)]
            naive=[project(f,np.full(8,.5),i) for i in (0,1)]
            d=[hd[i][C[i]] for i in (0,1)]
            R=float(p@(m-f)**2)+.03**2
            L=float(p@((m-h[0])**2-(m-h[1])**2))
            b=[float(p@(h[i]-oracle[i])**2) for i in (0,1)]
            assert L-(np.sqrt(R)+np.sqrt(b[0]))**2-1e-12<=truth<=L+(np.sqrt(R)+np.sqrt(b[1]))**2+1e-12;checks+=1
            ca=rng.choice(16,16384,p=p);cy=m[ca]+.03*rng.choice([-1.,1.],len(ca))
            va=rng.choice(16,16384,p=p);vy=m[va]+.03*rng.choice([-1.,1.],len(va))
            for n in (256,2048,16384):
                c,yy=ca[:n],cy[:n];v,zz=va[:n],vy[:n]
                env=[envelope(i,c,(X[c,i]+1)/2,ph[i],0.,1.)*(f[PLUS[i]]-f[MINUS[i]])**2 for i in (0,1)]
                bd=[upper(env[i],v,i) for i in (0,1)]
                ed=[upper(envelope(i,c,yy,hd[i],-M,M),v,i) for i in (0,1)]
                lo,hi,ur=joint(f,h,v,zz); u=np.sqrt(max(0,ur));w=np.sqrt(np.maximum(bd,0))
                cert=(lo-2*u*w[0]-w[0]**2,hi+2*u*w[1]+w[1]**2)
                intervals=[joint(f,oracle,v,zz)[:2],joint(f,naive,v,zz)[:2],(lo,hi),cert,direct(d,v,zz,ed)]
                st=stats.setdefault((rho,n),np.zeros((5,4)))
                for j,(l,u) in enumerate(intervals):
                    s=1 if l>0 else -1 if u<0 else 0
                    st[j]+=[s!=0,s!=0 and s!=np.sign(truth),l<=truth<=u,u-l]
        print('rho',rho,'truth',truth,flush=True)
    for (rho,n),a in stats.items():
        a[:,3]/=reps;print(rho,n,np.round(a,6).tolist())
    print('population checks',checks)
if __name__=='__main__':
    with threadpool_limits(limits=1):main()

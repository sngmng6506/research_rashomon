"""GOR-3 exploratory pure tensor encoder control.
Run: OPENBLAS_NUM_THREADS=1 python research/gor3_tensor_control.py
Fixed independent four-state inputs, all triple supports searched; no neural training.
Columns per method: plug-in accuracy, corrected accuracy, Hoeffding count/wrong,
true supports recovered, Hoeffding residual bound, residual risk minus noise,
dense-moment accuracy, EB known-noise count/wrong, EB unknown-noise count/wrong,
EB known-noise residual bound. Accuracy excludes true ties; counts include all pairs.
"""
import itertools
import numpy as np

rng = np.random.default_rng(6304)

def tensor_atoms(T):
    B = len(T)
    vs = []
    for k in range(3):
        a = np.moveaxis(T,k,1).reshape(B,2,4)
        u,_,_ = np.linalg.svd(a,full_matrices=False)
        vs.append(u[:,:,0])
    for _ in range(3):
        for k in range(3):
            if k == 0:
                v = np.einsum('bijk,bj,bk->bi',T,vs[1],vs[2])
            elif k == 1:
                v = np.einsum('bijk,bi,bk->bj',T,vs[0],vs[2])
            else:
                v = np.einsum('bijk,bi,bj->bk',T,vs[0],vs[1])
            vs[k] = v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-15)
    a = np.einsum('bijk,bi,bj,bk->b',T,*vs)
    return np.stack(vs,axis=1),a

def run(d,n,reps=12,K=6):
    sup = np.array(list(itertools.combinations(range(d),3)))
    B = len(sup)
    inc = np.zeros((B,d))
    inc[np.arange(B)[:,None],sup] = 1
    out = []
    for rep in range(reps):
        idx = rng.choice(B,6,replace=False)
        v = rng.normal(size=(6,3,2))
        v /= np.linalg.norm(v,axis=2,keepdims=True)
        amp = np.sqrt(np.array([.36,.25,.16,.12,.07,.04]))
        true = (amp**2)@inc[idx]
        L = np.sqrt(8)*np.sum(amp)+.3
        def data(n):
            x = rng.choice([-1.,1.],size=(n,d,2))
            z = np.einsum('naki,aki->nak',x[:,sup[idx],:],v).prod(axis=2)
            y = z@amp+.3*rng.choice([-1.,1.],size=n)
            return x,y
        X,Y = data(n)
        Z,Yv = data(n)
        T = np.array([np.einsum('n,ni,nj,nk->ijk',Y,X[:,i],X[:,j],X[:,k],optimize=True)/n for i,j,k in sup])
        q,a = tensor_atoms(T)
        e = a*a
        dense = np.sum(T*T,axis=(1,2,3))@inc
        base = np.argsort(-e)[:K]
        prop = np.argsort(-(e[base]@inc[base]),kind='stable')
        i,j = prop[:-1],prop[1:]
        w = 1+inc[:,i]-inc[:,j]
        chosen = []
        margin = np.zeros(d-1)
        for _ in range(K):
            score = (margin[None,:]+e[:,None]*w).min(axis=1)
            score[chosen] = -np.inf
            k = np.argmax(score)
            chosen.append(k)
            margin += e[k]*w[k]
        def metrics(sel):
            s = sup[sel]
            Q = q[sel]
            av = a[sel]
            zz = np.einsum('naki,aki->nak',Z[:,s,:],Q).prod(axis=2)
            g = zz@av
            qig = (zz*av)@inc[sel]
            J = (av**2)@inc[sel]
            residual = Yv-g
            corrected = J+2*(residual[:,None]*qig).mean(axis=0)
            G = np.sum(np.abs(av)*np.prod(np.sum(np.abs(Q),axis=2),axis=1))
            Gi = (np.abs(av)*np.prod(np.sum(np.abs(Q),axis=2),axis=1))@inc[sel]
            h = 2*(L+G)*Gi*np.sqrt(2*np.log(4*d/.05)/n)
            R = max(0,np.mean(residual**2)+(L+G)**2*np.sqrt(np.log(2/.05)/(2*n))-.09)
            mask = (corrected[:,None]-corrected[None,:])>R+h[:,None]+h[None,:]
            truth = true[:,None]-true[None,:]
            nontie = truth!=0
            def eb(v,width,log):
                return np.sqrt(2*v.var(axis=0,ddof=1)*log/n)+7*width*log/(3*(n-1))
            he = eb(2*residual[:,None]*qig,4*(L+G)*Gi,np.log(8*d/.05))
            re0 = np.mean(residual**2)+eb(residual**2,(L+G)**2,np.log(4/.05))
            re = max(0,re0-.09)
            mk = (corrected[:,None]-corrected[None,:])>re+he[:,None]+he[None,:]
            mk0 = (corrected[:,None]-corrected[None,:])>re0+he[:,None]+he[None,:]
            def acc(jj):
                return np.mean(np.sign((jj[:,None]-jj[None,:])[nontie])==np.sign(truth[nontie]))
            return [acc(J),acc(corrected),int(mask.sum()),int(np.sum(mask & (truth<=0))),len(set(sel)&set(idx)),R,np.mean(residual**2)-.09,acc(dense),int(mk.sum()),int((mk & (truth<=0)).sum()),int(mk0.sum()),int((mk0 & (truth<=0)).sum()),re]
        out.append([metrics(base),metrics(np.array(chosen))])
    arr = np.array(out)
    print(d,n,reps,K,'mean',arr.mean(axis=0),'counts',arr[:,:,2:4].sum(axis=0),flush=True)

if __name__ == '__main__':
    for d,n,K in [(12,8192,3),(12,8192,6),(12,32768,6)]:
        run(d,n,12,K)

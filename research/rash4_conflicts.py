"""RASH-4: projected ellipsoid conflict cores on fixed empirical OLS data."""
import itertools as it
import time, json
from collections import Counter
from functools import lru_cache
import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.optimize import nnls
from sklearn.datasets import load_diabetes, load_linnerud

def make_oracle(a,V,eps):
    # exact marginal projection onto touched coordinates, in exact arithmetic
    stats=Counter()
    @lru_cache(None)
    def check(edges):
        stats['calls']+=1
        if not edges:return 1
        S=sorted(set(it.chain.from_iterable(edges)));b=a[S];W=V[np.ix_(S,S)];p=len(S);idx={v:i for i,v in enumerate(S)}
        H=np.linalg.inv(W);L=cholesky(H,lower=True);Li=solve_triangular(L,np.eye(p),lower=True)
        r=np.sqrt(eps*np.diag(W));opts=[(1,-1) if abs(x)<=t else (int(np.sign(x)),) for x,t in zip(b,r)]
        I=np.eye(p);A=np.vstack([I,[I[idx[i]]-I[idx[j]] for i,j in edges]])
        # Strict inequalities use a topological repair; cycles cannot be strict.
        adj=[[] for _ in S];indeg=np.zeros(p,int)
        for i,j in edges:adj[idx[j]].append(idx[i]);indeg[idx[i]]+=1
        todo=list(np.flatnonzero(indeg==0));order=[]
        for j in todo:
            order.append(j)
            for i in adj[j]:
                indeg[i]-=1
                if indeg[i]==0:todo.append(i)
        if len(order)<p:return -1
        low=np.inf
        for s in it.product(*opts):
            s=np.array(s);G=A*s;M=G@Li.T
            lam,_=nnls(M.T,-L.T@b,maxiter=2000);u=M.T@lam
            low=min(low,2*lam@(-G@b)-u@u);stats['orthants']+=1
            x=np.maximum(s*(b+Li.T@u),0)
            for j in order:
                for i in adj[j]:x[i]=max(x[i],x[j]+1e-7)
            delta=s*x-b
            if delta@H@delta<eps-1e-7:return 1
        return -1 if low>eps+1e-7 else 0
    return check,stats

def run(name,X,y,k):
    X=X-X.mean(0);y=y-y.mean();C=X.T@X/len(X);b=np.linalg.solve(C,X.T@y/len(X));risk=np.mean((y-X@b)**2);w=1/np.sqrt(np.diag(np.linalg.inv(C)));a=b*w;V=(w[:,None]*np.linalg.inv(C))*w[None,:];d=len(a)
    for rel in (.01,.05,.1):
        eps=rel*risk;check,stats=make_oracle(a,V,eps);st=time.perf_counter();candidates=[]
        for T in it.combinations(range(d),k):
            E=tuple(sorted((i,j) for i in T for j in range(d) if j not in T))
            if all(check((e,))==1 for e in E):candidates.append((T,E))
        labels=[check(E) for _,E in candidates];base_t=time.perf_counter()-st;base_calls=stats.copy()
        # deterministic greedy deletion, not minimum cardinality. Reuse known conflicts.
        cores=[];counts=Counter();st=time.perf_counter();uncertain=0
        for (T,E),label in zip(candidates,labels):
            if label!=-1:continue
            if any(set(c)<=set(E) for c in cores):counts['reuse']+=1;continue
            core=E
            for e in E:
                rest=tuple(x for x in core if x!=e)
                if check(rest)==-1:core=rest
            if not all(check(tuple(x for x in core if x!=e))==1 for e in core):uncertain+=1;continue
            assert check(core)==-1
            cores.append(core)
        for (_,E),label in zip(candidates,labels):
            hit=any(set(c)<=set(E) for c in cores);assert not hit or label==-1
            if label==-1:
                counts['covered']+=hit
                counts['size2']+=any(len(c)<=2 and set(c)<=set(E) for c in cores)
                counts['size3']+=any(len(c)<=3 and set(c)<=set(E) for c in cores)
        print(json.dumps(dict(name=name,rel=rel,pair=len(labels),joint=labels.count(1),infeasible=labels.count(-1),unresolved=labels.count(0),cores=len(cores),size_hist=dict(Counter(map(len,cores))),coverage=dict(counts),unknown_core=uncertain,base_calls=dict(base_calls),extra_calls=dict(stats-base_calls),base_seconds=base_t,core_seconds=time.perf_counter()-st,example=cores[0] if cores else None)),flush=True)

        # Transfer the frozen top-k conflict dictionary to different top-set sizes.
        # Evaluation enumerates reference labels independently of the dictionary.
        if name=='diabetes' and rel in (.05,.1):
            for kk in (2,4):
                test=[]
                for T in it.combinations(range(d),kk):
                    E=tuple(sorted((i,j) for i in T for j in range(d) if j not in T))
                    if all(check((e,))==1 for e in E):test.append(E)
                before=stats.copy();tt=time.perf_counter();truth=[check(E) for E in test];direct=time.perf_counter()-tt
                tt=time.perf_counter();hit=[any(set(c)<=set(E) for c in cores) for E in test];lookup=time.perf_counter()-tt
                assert all(not h or t==-1 for h,t in zip(hit,truth))
                print(json.dumps(dict(transfer=kk,rel=rel,pair=len(test),joint=truth.count(1),infeasible=truth.count(-1),unresolved=truth.count(0),rejected=sum(hit),direct_seconds=direct,lookup_seconds=lookup,extra_calls=dict(stats-before))),flush=True)


if __name__=='__main__':
    X,y=load_diabetes(return_X_y=True);run('diabetes',X,y,3)
    X,Y=load_linnerud(return_X_y=True);run('linnerud',X,Y[:,0],1)

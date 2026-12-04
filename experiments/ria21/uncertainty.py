"""Sequential current-session diagnostic pilot; no model inference in Python."""
import sys, json, hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ria18'))
from fullrank import task, S,D,I,P,N,K3,pairs,order,error,make_pipeline,StandardScaler,LogisticRegression
IDS=[f'F{i:02d}' for i in range(P)]
ARMS=('RE3','RE3U')
def save(p,v): p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def load(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def diagnostic(seed,f):
    # Replay the same generator and diagnostic observations as fullrank.task.
    rng=np.random.default_rng(seed);c=np.zeros(len(S));c[:P]=rng.normal(0,.4,P)
    for d in ([],[2],[3],[2,3],[4])[f]:
        c[rng.choice(np.flatnonzero(D==d),5,replace=False)]=rng.normal(0,1,5)
    def sample():
        x=rng.choice([-1.,1.],(N,P));b=np.column_stack([x[:,s].prod(1) for s in S]);return b,b@c+rng.normal(0,.5,N)
    sample();b,t=sample();ix=rng.permutation(P)
    v=b[:,:K3]*t[:,None];z=v.sum(0);w=(v*v).sum(0);ys=(t*t).sum()
    raw=(z*z-w)/(N*(N-1));scale=ys/N
    # Delete-one U-statistic and its own random normalizer.
    rawloo=((z-v)**2-(w-v*v))/((N-1)*(N-2))
    sloo=(ys-t*t)/(N-1)
    eloo=(rawloo@I[:,:K3].T)/sloo[:,None]
    rloo=1-rawloo.sum(1)/sloo
    def se(a): return np.sqrt((N-1)/N*np.sum((a-a.mean(0))**2,axis=0))
    return (raw@I[:,:K3].T/scale)[ix], se(eloo)[ix],1-raw.sum()/scale,float(se(rloo))

def make_task(seed,f):
    R,E,J,_=task(seed,f);e,se,u,su=diagnostic(seed,f)
    assert np.allclose(e,E[:,2],atol=5.1e-9,rtol=0)
    return np.c_[R,E],np.round(se,4),round(float(u),4),round(su,4),J

def pair_input(t,a):
    A,se,u,su,J=t;X,y,ij=pairs(A,J)
    if a=='RE3U':
        extra=np.array([[se[i],se[j],se[i]-se[j],(A[i,-1]-A[j,-1])/max(se[i]+se[j],1e-6),u,su,*((A[i]-A[j])*u)] for i,j in ij]);X=np.c_[X,extra]
    return X,y,ij

def prepare(root):
    root.mkdir(parents=True,exist_ok=False)
    tr=[make_task(108000+100*f+k,f) for f in range(3) for k in range(20)]
    models={}
    for a in ARMS:
        b=[pair_input(t,a) for t in tr];models[a]=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=1000)).fit(np.concatenate([x[0] for x in b]),np.concatenate([x[1] for x in b]))
    cases=[(f,k) for f in range(5) for k in range(2)];np.random.default_rng(121021).shuffle(cases)
    main=[];extra=[];ref=[]
    for j,(f,k) in enumerate(cases):
        t=make_task(121000+100*f+k,f);A,se,u,su,J=t;tid=f'Q{j:02d}'
        pred={'Borda':np.argsort(A[:,:3].mean(1),kind='stable').tolist(),'U3':np.argsort(-A[:,-1],kind='stable').tolist()}
        for a in ARMS:
            x,_,ij=pair_input(t,a);q=np.zeros((P,P))
            for (i,l),v in zip(ij,models[a].predict_proba(x)[:,1]):q[i,l]=v
            pred[a]=order((q+1-q.T)/2)
        # Fixed conservative direct rule: retain Borda direction unless energy difference > 2*(sum of marginal SEs).
        base=pred['Borda'];pos=np.argsort(base);q=np.zeros((P,P))
        for i in range(P):
            for j2 in range(P):
                if i!=j2:
                    gap=A[i,-1]-A[j2,-1];q[i,j2]=float(gap>0) if abs(gap)>2*(se[i]+se[j2]) else float(pos[i]<pos[j2])
        pred['guard']=order(q)
        main.append({'task':tid,'rows':A.tolist()});extra.append({'task':tid,'se3':se.tolist(),'unexplained':u,'unexplained_se':su})
        ref.append({'task':tid,'family':f,'truth':np.argsort(-J).tolist(),'errors':{a:int(error(v,J)) for a,v in pred.items()}})
    for n,v in [('RE3',main),('extra',extra),('reference',ref)]:save(root/(n+'.json'),v)
    save(root/'manifest.json',{'hashes':{p.name:sha(p) for p in root.glob('*.json')},'n':len(ref)})
    print('prepared',len(ref),'tasks; 70 energy replay checks passed; references not printed')

def score(root,pred):
    for p,h in load(root/'manifest.json')['hashes'].items():assert sha(root/p)==h
    refs=load(root/'reference.json');r=load(pred);assert set(r)==set(ARMS)
    rows=[]
    for t in refs:
        tid=t['task'];pos={v:i for i,v in enumerate(t['truth'])};d={'task':tid,'family':t['family'],**t['errors']}
        for a in ARMS:
            rank=r[a][tid];assert sorted(rank)==list(range(P));d['GPT_'+a]=sum(pos[i]>pos[j] for k,i in enumerate(rank) for j in rank[k+1:])
        rows.append(d)
    for a in ARMS:assert set(r[a])=={t['task'] for t in refs}
    print(json.dumps({'rows':rows,'totals':{k:sum(r[k] for r in rows) for k in rows[0] if k not in ('task','family')},'response_sha256':sha(pred)},indent=2))

if __name__=='__main__':
    with threadpool_limits(limits=1):
        if sys.argv[1]=='prepare':prepare(Path(sys.argv[2]))
        else:score(Path(sys.argv[2]),Path(sys.argv[3]))

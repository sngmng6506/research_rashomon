"""Nested same-session prompt pilot: generate first, manually freeze ranks, then score."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ria18'))
from fullrank import task, arm, pairs, order, error, P, N, make_pipeline, StandardScaler, LogisticRegression

ARMS = ('R', 'RE2', 'RE3')
IDS = [f'F{i:02d}' for i in range(P)]

def save(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + '\n')

def prepare(root):
    root.mkdir(parents=True, exist_ok=False)
    # Same fixed development distribution as RIA-18; fresh test seeds and random task order.
    train = [task(108000+100*f+k, f) for f in range(3) for k in range(20)]
    models = {}
    for name in ARMS:
        b = [pairs(arm(R,E,name),J) for R,E,J,_ in train]
        models[name] = make_pipeline(StandardScaler(), LogisticRegression(C=1,max_iter=1000)).fit(np.concatenate([v[0] for v in b]),np.concatenate([v[1] for v in b]))
    cases = [(f,k) for f in range(5) for k in range(2)]
    np.random.default_rng(120020).shuffle(cases)
    prompts = {a:[] for a in ARMS}; refs = []
    for j,(f,k) in enumerate(cases):
        R,E,J,_ = task(120000+100*f+k, f); tid = f'S{j:02d}'
        preds = {'Borda':np.argsort(R.mean(1),kind='stable').tolist(), 'U2':np.argsort(-E[:,1],kind='stable').tolist(), 'U3':np.argsort(-E[:,2],kind='stable').tolist()}
        for name in ARMS:
            A=arm(R,E,name); x,_,ij=pairs(A,J); prob=models[name].predict_proba(x)[:,1]; q=np.zeros((P,P))
            for (i,l),v in zip(ij,prob): q[i,l]=v
            preds[name]=order((q+1-q.T)/2)
            prompts[name].append({'task':tid,'features':[{'id':i,'values':row.tolist()} for i,row in zip(IDS,A)]})
        refs.append({'task':tid,'family':f,'truth':np.argsort(-J).tolist(),'errors':{a:int(error(v,J)) for a,v in preds.items()}})
    for a,v in prompts.items():save(root/(a+'.json'),v)
    save(root/'reference.json',refs)
    save(root/'manifest.json',{'arms':list(ARMS),'tasks':len(refs),'hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.glob('*.json')}})

def score(root, response):
    manifest=json.loads((root/'manifest.json').read_text())
    for p,h in manifest['hashes'].items():
        if hashlib.sha256((root/p).read_bytes()).hexdigest()!=h:raise ValueError('input changed')
    refs=json.loads((root/'reference.json').read_text()); resp=json.loads(response.read_text())
    assert set(resp)==set(ARMS)
    rows=[]
    for ref in refs:
        t=ref['task'];pos={v:i for i,v in enumerate(ref['truth'])}; out={'task':t,'family':ref['family'],**ref['errors']}
        for a in ARMS:
            rank=resp[a][t]
            if not isinstance(rank,list) or len(rank)!=P or set(rank)!=set(IDS):raise ValueError('invalid permutation')
            ix=[IDS.index(v) for v in rank];out['GPT_'+a]=sum(pos[i]>pos[j] for k,i in enumerate(ix) for j in ix[k+1:])
        rows.append(out)
    for a in ARMS:assert set(resp[a])=={r['task'] for r in refs}
    keys=[k for k in rows[0] if k not in ('task','family')]
    result={'rows':rows,'totals':{k:sum(r[k] for r in rows) for k in keys},'response_sha256':hashlib.sha256(response.read_bytes()).hexdigest()}
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    with threadpool_limits(limits=1):
        if sys.argv[1]=='prepare':prepare(Path(sys.argv[2]))
        else:score(Path(sys.argv[2]),Path(sys.argv[3]))

"""Fresh static pair-correction benchmark. No LLM simulation."""
import hashlib
import itertools
import json
import os
import sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
# Repo layout: experiments/ria16 and experiments/ria13 are siblings.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ria13'))
from consensus import task, unpack, features

ARMS=('R','E2','RE2','E3','RE3')
SYSTEM=('You are correcting unanimously agreed feature-importance pair relations. '
        'The target is predictive squared-loss intrinsic importance J_i=E[(E[Y|X]-E[Y|X_without_i])^2], not causality. '
        'Inputs are independent uniform +/-1 coordinates; regression may contain omitted higher-order interactions. '
        'Each candidate is oriented as above > below in all three existing reports. '
        'Return only a JSON array of candidate IDs you would reverse. All omitted candidates keep their current relation. '
        'Minimize wrong relations: a false reversal costs as much as missing a true reversal. Do not invent data.')

def digest(b):return hashlib.sha256(b).hexdigest()
def save(path,obj):
    path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(path):return json.loads(path.read_text())
def score(y,selected):
    a=np.asarray(selected,bool); y=np.asarray(y,bool)
    if a.shape!=y.shape:raise ValueError('shape mismatch')
    c=int(np.sum(y&a));w=int(np.sum(~y&a));return dict(pairs=len(y),errors=int(y.sum()),correct=c,false=w,net=c-w)
def validate(raw,ids):
    obj=json.loads(raw)
    if not isinstance(obj,list) or not all(isinstance(x,str) for x in obj) or len(set(obj))!=len(obj) or not set(obj)<=set(ids):raise ValueError('expected unique candidate IDs')
    return [x in obj for x in ids]
def packet(task_id,arm,R,E):
    rows=[]
    for i in range(len(R)):
        row={'id':f'C{i:02d}'}
        if 'R' in arm:row['ranks_fraction_of_p']=np.round(R[i].reshape(3,3),8).tolist()
        if 'E' in arm:row['energy_estimates']=np.round(E[i,:6 if arm.endswith('2') else 9].reshape(-1,3),8).tolist()
        rows.append(row)
    return {'task':task_id,'arm':arm,'system':SYSTEM,'input':{'p':10,'n_fit':256,'n_diagnostic':256,'report_order':['linear Ridge coefficient magnitude','quadratic Ridge support energy','ExtraTrees permutation importance'],'rank_rows':'above, below, gap (each contains three reports); smaller rank is higher','energy_rows':'orders 1..k; above energy, below energy, below-minus-above; cumulative unbiased Walsh U-statistic numerators divided by diagnostic mean Y^2; finite-sample values may be negative','candidates':rows}}

def prepare(root):
    root.mkdir(parents=True,exist_ok=True)
    if any(root.iterdir()):raise ValueError('prepare requires empty output directory')
    # Fresh development and test seeds, never reuse RIA-12/13 tasks.
    tr=[row for f in range(3) for k in range(20) for row in task(96000+100*f+k,f)]
    R,E,y,_=unpack(tr);R=np.round(R,8);E=np.round(E,8)
    models={k:make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=1000)).fit(v,y) for k,v in features(R,E).items()}
    # Calibrate direct sign-gap thresholds only on development data, no test labels.
    grid=[0.,.025,.05,.1,.2,.4,.8,1.6,float('inf')]
    thresholds={str(k):max(grid,key=lambda th:(score(y,E[:,3*k-1]>th)['net'],th)) for k in (2,3)}
    prompts=[];refs={};baseline={}; groups={}
    # IDs are shuffled to avoid revealing family via ordering.
    cases=list(itertools.product(range(5),range(20,30)));np.random.default_rng(96160).shuffle(cases)
    for j,(f,k) in enumerate(cases):
        rows=task(96000+100*f+k,f)
        if not rows:raise ValueError('empty consensus task')
        R,E,y,_=unpack(rows);R=np.round(R,8);E=np.round(E,8);tid=f'T{j:03d}';refs[tid]=y.tolist();groups[tid]=f
        for arm in ARMS:prompts.append(packet(tid,arm,R,E))
        baseline[tid]={'keep':score(y,np.zeros(len(y),bool))}
        for name,v in features(R,E).items():
            prob=models[name].predict_proba(v)[:,1]
            for th in (.5,.8):baseline[tid][f'{name}_{th}']=score(y,prob>=th)
        for k in (2,3):baseline[tid][f'direct{k}']=score(y,E[:,3*k-1]>thresholds[str(k)])
    save(root/'prompts.json',prompts);save(root/'reference.json',{'labels':refs,'family':groups});save(root/'baselines.json',baseline)
    save(root/'manifest.json',{'tasks':len(refs),'arms':list(ARMS),'development_seeds':'96000+100*f+k, f=0..2,k=0..19','test_seeds':'96000+100*f+k, f=0..4,k=20..29','thresholds':{k:str(v) for k,v in thresholds.items()},'hashes':{p:digest((root/p).read_bytes()) for p in ('prompts.json','reference.json','baselines.json')}})
    print('manifest',load(root/'manifest.json'));print('baseline totals',totals(baseline))

def totals(base):
    return {m:{k:sum(task[m][k] for task in base.values()) for k in ('pairs','errors','correct','false','net')} for m in next(iter(base.values()))}

def check_inputs(root):
    man=load(root/'manifest.json')
    for p,h in man['hashes'].items():
        if digest((root/p).read_bytes())!=h:raise ValueError(f'changed input: {p}')
    return man

def infer(root):
    # Explicit opt-in by running this command with a configured provider. Only prompts sent.
    from openai import OpenAI
    check_inputs(root);model=os.environ['RIA_MODEL'];client=OpenAI(max_retries=0,timeout=120)
    out=root/'responses.jsonl'
    if out.exists():raise ValueError('refusing to overwrite responses; preserve failed/partial run')
    with out.open('x') as f:
        for p in load(root/'prompts.json'):
            import time
            start=time.monotonic();record={'task':p['task'],'arm':p['arm'],'requested_model':model}
            try:
                r=client.chat.completions.create(model=model,messages=[{'role':'system','content':p['system']},{'role':'user','content':json.dumps(p['input'],sort_keys=True)}])
                record.update(raw=r.choices[0].message.content,model=r.model,usage=r.usage.model_dump() if r.usage else None)
            except Exception as exc:record.update(raw=None,error=type(exc).__name__)
            record['seconds']=time.monotonic()-start;f.write(json.dumps(record)+'\n');f.flush()

def evaluate(root,responses):
    check_inputs(root);ref=load(root/'reference.json')['labels'];base=load(root/'baselines.json');prompts=load(root/'prompts.json')
    rec={}
    for line in responses.read_text().splitlines():
        r=json.loads(line);key=(r['task'],r['arm']);
        if key in rec:raise ValueError('duplicate response')
        rec[key]=r
    expected={(p['task'],p['arm']) for p in prompts}
    if not set(rec)<=expected:raise ValueError('unknown response')
    scored={t:{} for t in ref}; failures={a:0 for a in ARMS}
    for p in prompts:
        tid,arm=p['task'],p['arm'];ids=[r['id'] for r in p['input']['candidates']]
        try:sel=validate(rec[tid,arm]['raw'],ids)
        except (ValueError,TypeError,KeyError):sel=[False]*len(ids);failures[arm]+=1
        scored[tid][arm]=score(ref[tid],sel)
    # Missing or malformed response means no correction; no outcome-conditioned retry.
    summary=totals(scored);paired={a:float(np.mean([(scored[t][a]['net']-base[t][a+'_0.5']['net'])/scored[t][a]['pairs'] for t in ref])) for a in ARMS}
    print(json.dumps({'totals':summary,'failed_or_missing':failures,'paired_mean_net_gain_over_same_arm_logistic':paired},indent=2))
    return summary,failures

def smoke(root):
    check_inputs(root);ps=load(root/'prompts.json');refs=load(root/'reference.json')['labels'];checks=0
    for p in ps:
        ids=[r['id'] for r in p['input']['candidates']];assert len(ids)==len(refs[p['task']]);checks+=1
        assert validate('[]',ids)==[False]*len(ids);checks+=1
        for bad in ('{}','["bad"]',json.dumps([ids[0],ids[0]])):
            try:validate(bad,ids)
            except ValueError:checks+=1
            else:raise AssertionError('invalid accepted')
    # Test harness only: empty response means keep, never treat as LLM output.
    empty=root/'smoke_empty.jsonl';empty.write_text('');s,f=evaluate(root,empty);empty.unlink()
    assert all(v['net']==0 for v in s.values()) and all(v==len(refs) for v in f.values());checks+=1
    print('smoke checks',checks)

if __name__=='__main__':
    action,root=sys.argv[1],Path(sys.argv[2]);
    with threadpool_limits(limits=1):
        if action=='evaluate':evaluate(root,Path(sys.argv[3]))
        else:{'prepare':prepare,'infer':infer,'smoke':smoke}[action](root)

"""Offline RE3-only pilot; preserves RIA-16 prompts, no inference here."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import statistics
import tempfile
import zipfile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n'


def inputs(root):
    m = load(root / 'manifest.json')
    for name in ('prompts.json', 'reference.json', 'baselines.json'):
        if sha((root / name).read_bytes()) != m['hashes'][name]:
            raise ValueError('Changed RIA-16 input: ' + name)
    ps = [p for p in load(root / 'prompts.json') if p['arm'] == 'RE3']
    if len(ps) != m['tasks'] or len({p['task'] for p in ps}) != len(ps):
        raise ValueError('Unexpected task catalog')
    return sorted(ps, key=lambda p: p['task']), m


def text_prompt(p):
    # The manual UI cannot enforce separate system/user roles; preserve text only.
    return p['system'] + '\n\n' + json.dumps(p['input'], sort_keys=True) + '\n'


def export(root, dest, limit):
    ps, m = inputs(root)
    if not 1 <= limit <= len(ps):
        raise ValueError('Invalid task count')
    ps = ps[:limit]
    payloads = {p['task'] + '.txt': text_prompt(p) for p in ps}
    man = {'arm': 'RE3', 'selection': 'first lexicographically sorted task IDs; no outcome-based selection',
           'tasks': [p['task'] for p in ps], 'source_prompt_sha256': m['hashes']['prompts.json'],
           'files': {name: sha(v.encode('utf-8')) for name, v in payloads.items()}}
    template = {'model': '', 'settings': '', 'responses': [{'task': p['task'], 'raw': None} for p in ps]}
    readme = ('Use one fresh independent model session for each .txt file; do not provide the repository, '
              'answers, other tasks, tools or this conversation. Paste the entire file as a single user message. '
              'Use the same model and settings throughout; keep the first raw response verbatim as a JSON string '
              'in responses.json. Example: "raw": "[\\"C01\\"]". Use null for a failed or missing response. '
              'Do not correct malformed output or retry after seeing scores. Set model and settings. '
              'This is an exploratory UI pilot (system and user roles merged), not the RIA-16 API protocol. '
              'The five-task package is a feasibility subset, not a confirmatory benchmark. '
              'Do not send the response template or manifest to the evaluated model.\n')
    with zipfile.ZipFile(dest, 'x', compression=zipfile.ZIP_DEFLATED) as z:
        for name, v in payloads.items(): z.writestr('prompts/' + name, v)
        z.writestr('manifest.json', dump(man))
        z.writestr('responses.json', dump(template))
        z.writestr('README.txt', readme)
    return man


def validate(raw, ids):
    if not isinstance(raw, str):
        raise ValueError('Missing response')
    obj = json.loads(raw)
    if not isinstance(obj, list) or not all(isinstance(v, str) for v in obj):
        raise ValueError('Not a list of strings')
    if len(set(obj)) != len(obj) or not set(obj) <= set(ids):
        raise ValueError('Duplicate or unknown candidate')
    return set(obj)


def score(root, bundle, response):
    ps, m = inputs(root)
    with zipfile.ZipFile(bundle) as z:
        man = json.loads(z.read('manifest.json'))
        n = len(man['tasks'])
        if not 1 <= n <= len(ps) or man['arm'] != 'RE3' or man['source_prompt_sha256'] != m['hashes']['prompts.json']:
            raise ValueError('Invalid bundle')
        ps = ps[:n]
        if man['tasks'] != [p['task'] for p in ps]:
            raise ValueError('Changed task selection')
        for p in ps:
            name = p['task'] + '.txt'
            data = z.read('prompts/' + name)
            if sha(data) != man['files'][name] or data != text_prompt(p).encode('utf-8'):
                raise ValueError('Changed prompt')
    response_obj = load(response)
    if not all(isinstance(response_obj.get(k), str) and response_obj[k].strip() for k in ('model','settings')):
        raise ValueError('Record model and settings before scoring')
    rec = {}
    for r in response_obj['responses']:
        if r['task'] in rec or r['task'] not in man['tasks']:
            raise ValueError('Duplicate or unknown task response')
        rec[r['task']] = r['raw']
    ref = load(root / 'reference.json')['labels']
    base = load(root / 'baselines.json')
    rows = []
    for p in ps:
        t = p['task']; ids = [r['id'] for r in p['input']['candidates']]; y = ref[t]
        if len(ids) != len(y): raise ValueError('Mismatched reference')
        try:
            selected = validate(rec.get(t), ids); failed = False
        except (ValueError, TypeError):
            selected = set(); failed = True
        correct = sum(v == 1 and k in selected for k,v in zip(ids,y))
        false = sum(v == 0 and k in selected for k,v in zip(ids,y))
        rows.append({'task':t,'pairs':len(y),'errors':sum(y),'correct':correct,'false':false,'net':correct-false,
                     'failed':failed,'logistic_net':base[t]['RE3_0.5']['net'],'direct_net':base[t]['direct3']['net']})
    totals = {k:sum(r[k] for r in rows) for k in ('pairs','errors','correct','false','net','failed','logistic_net','direct_net')}
    paired = {k:statistics.mean((r['net']-r[k])/r['pairs'] for r in rows) for k in ('logistic_net','direct_net')}
    return {'model':response_obj['model'],'settings':response_obj['settings'],'tasks':n,'totals':totals,
            'mean_normalized_gain_difference':paired,'rows':rows,
            'response_sha256':sha(response.read_bytes()),'warning':'Exploratory manual UI protocol; missing/invalid = keep, not independent API replication.'}


def selftest(root):
    ps, _ = inputs(root)
    checks = 0
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        for n in (5,50):
            bundle = d / f'{n}.zip'; man = export(root,bundle,n)
            with zipfile.ZipFile(bundle) as z:
                assert set(z.namelist()) == {'manifest.json','responses.json','README.txt'} | {'prompts/'+t+'.txt' for t in man['tasks']};checks+=1
                r = json.loads(z.read('responses.json'))
                for p in ps[:n]:
                    assert z.read('prompts/'+p['task']+'.txt').decode() == text_prompt(p);checks+=1
            r.update(model='TEST_FIXTURE_NOT_LLM',settings='synthetic parser test')
            path=d/'responses.json'
            path.write_text(dump(r)); a=score(root,bundle,path)
            assert a['totals']['failed']==n and a['totals']['net']==0;checks+=1
            for entry in r['responses']:entry['raw']='[]'
            path.write_text(dump(r)); a=score(root,bundle,path)
            assert a['totals']['failed']==0 and a['totals']['net']==0;checks+=1
            # Invalid candidate, malformed JSON and missing task all fail closed.
            r['responses'][0]['raw']='["unknown"]';r['responses'][1]['raw']='not json';r['responses'].pop()
            path.write_text(dump(r));a=score(root,bundle,path)
            assert a['totals']['failed']==3 and a['totals']['net']==0;checks+=1
            r['responses'].append(r['responses'][0]);path.write_text(dump(r))
            try: score(root,bundle,path)
            except ValueError: checks+=1
            else:raise AssertionError('Accepted duplicate')
        # Test score against hand-computable raw outputs, not an actual model.
        bundle=d/'5.zip';ref=load(root/'reference.json')['labels']
        with zipfile.ZipFile(bundle) as z:r=json.loads(z.read('responses.json'))
        r.update(model='TEST_FIXTURE_NOT_LLM',settings='oracle scorer unit test')
        for entry,p in zip(r['responses'],ps[:5]):entry['raw']=json.dumps([v['id'] for v,y in zip(p['input']['candidates'],ref[p['task']]) if y])
        path.write_text(dump(r));a=score(root,bundle,path)
        assert a['totals']['correct']==a['totals']['errors'] and a['totals']['false']==0;checks+=1
        # Deliberately alter one prompt and verify it is rejected.
        bad=d/'tampered.zip'
        with zipfile.ZipFile(bundle) as z,zipfile.ZipFile(bad,'w') as w:
            for name in z.namelist():w.writestr(name,z.read(name)+(b'X' if name=='prompts/T000.txt' else b''))
        try:score(root,bad,path)
        except ValueError:checks+=1
        else:raise AssertionError('Accepted changed prompt')
    print('offline workflow assertions:',checks)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['export','score','selftest']);p.add_argument('root',type=Path);p.add_argument('--bundle',type=Path);p.add_argument('--limit',type=int,default=50);p.add_argument('--responses',type=Path);a=p.parse_args()
    if a.action=='export': print(dump(export(a.root,a.bundle,a.limit)))
    elif a.action=='score':print(dump(score(a.root,a.bundle,a.responses)))
    else:selftest(a.root)

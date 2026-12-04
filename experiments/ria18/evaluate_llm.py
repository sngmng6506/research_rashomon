"""Frozen RIA-18 full-permutation evaluation; no inference on import."""
import argparse
import hashlib
import itertools
import json
import statistics
from pathlib import Path

ARMS = ('R', 'E2', 'RE2', 'E3', 'RE3')
# Hashes of the executed RIA-18 fixture, not a self-generated manifest.
HASHES = {'prompts.json': '3f2304c18e9c567b98c9516b7d5f61a70b1b5fa4d5eb295ef6ad0f2ea75241ae',
          'reference.json': '14960b581e56451272fbc2b90df115894e22294b710fe7bc3a1a38b639e23174',
          'totals.json': '10731dff77d6d86457f13b7f1547d5350ef6951f88950f38f908d5a02000cd76'}


def load(root):
    data = {}
    for name, expected in HASHES.items():
        raw = (root / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError('Frozen RIA-18 artifact differs: ' + name)
        data[name] = json.loads(raw)
    prompts = {(p['task'], p['arm']): p['input'] for p in data['prompts.json']}
    refs = {r['task']: r for r in data['reference.json']}
    if len(refs) != 50 or len(prompts) != 250 or set(prompts) != set(itertools.product(refs, ARMS)):
        raise ValueError('Unexpected frozen catalog')
    return prompts, refs


def parse(raw, ids):
    if not isinstance(raw, str):
        raise ValueError('Missing response')
    order = json.loads(raw)
    if not isinstance(order, list) or not all(isinstance(i, str) for i in order) or len(order) != len(ids) or set(order) != set(ids):
        raise ValueError('Expected full permutation')
    return [ids.index(i) for i in order]


def distance(a, b):
    if len(a) != len(b) or len(set(a)) != len(a) or set(a) != set(b):
        raise ValueError('Not permutations of identical items')
    pos = {v: i for i, v in enumerate(b)}
    return sum(pos[i] > pos[j] for i, j in itertools.combinations(a, 2))


def evaluate(root, responses, arm='RE3'):
    prompts, refs = load(root)
    rec = {}
    for line in responses.read_text().splitlines():
        r = json.loads(line)
        key = r['task'], r['arm']
        if key not in prompts or key in rec:
            raise ValueError('Unknown or duplicate response: ' + str(key))
        if not isinstance(r.get('model'), str) or not r['model'].strip() or not isinstance(r.get('settings'), str) or not r['settings'].strip():
            raise ValueError('Record model and settings for every response')
        rec[key] = r
    keys = sorted(k for k in prompts if k[1] == arm)
    configs = {(rec[k]['model'], rec[k]['settings']) for k in keys if k in rec}
    if len(configs) > 1:
        raise ValueError('Mixed model configurations within arm')
    rows = []
    for t, a in keys:
        p, ref = prompts[t,a], refs[t]
        ids = [v['id'] for v in p['features']]
        try:
            rank = parse(rec.get((t,a), {}).get('raw'), ids)
        except (ValueError, TypeError):
            rank = None
        b = ref['metrics']['Borda'][0]
        loss = None if rank is None else distance(rank, ref['truth'])
        # Operational fallback uses existing Borda ranks. For E-only arms this is
        # extra information; report valid-only separately and never hide failures.
        rows.append({'task': t, 'family': ref['family'], 'pairs': len(ids)*(len(ids)-1)//2,
                     'llm_error': loss, 'operational_error': b if loss is None else loss,
                     'Borda': b, 'same_arm': ref['metrics'][a][0], 'U3': ref['metrics']['U3'][0]})
    valid = [r for r in rows if r['llm_error'] is not None]
    def compare(rs, loss):
        return {'tasks': len(rs), 'errors': sum(r[loss] for r in rs),
                'baseline_errors': {k: sum(r[k] for r in rs) for k in ('Borda','same_arm','U3')},
                'mean_normalized_gain': {k: statistics.mean((r[k]-r[loss])/r['pairs'] for r in rs) if rs else None for k in ('Borda','same_arm','U3')}}
    return {'arm':arm, 'configuration': sorted(configs), 'missing_or_invalid':len(rows)-len(valid),
            'operational_Borda_fallback':compare(rows,'operational_error'), 'valid_only_selection_biased':compare(valid,'llm_error'),
            'by_family_operational':{str(f):compare([r for r in rows if r['family']==f],'operational_error') for f in range(5)},
            'response_sha256':hashlib.sha256(responses.read_bytes()).hexdigest(), 'rows':rows}


def export(root, output, arm):
    prompts, _ = load(root)
    # No truth, family, scores, or task ID is sent as part of the model input.
    with output.open('x') as f:
        for (t,a), p in sorted(prompts.items()):
            if a == arm:
                f.write(json.dumps({'task':t,'arm':a,'input':p})+'\n')


if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('action',choices=('export','score')); p.add_argument('root',type=Path); p.add_argument('file',type=Path); p.add_argument('--arm',choices=ARMS,default='RE3'); a=p.parse_args()
    if a.action=='export': export(a.root,a.file,a.arm)
    else: print(json.dumps(evaluate(a.root,a.file,a.arm),indent=2))

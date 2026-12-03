"""Build five isolated prompt arms from pre-evaluation RIA-7-format packets.
No external inference, no ground-truth inputs, no credentials required.
"""
import json
import random
import sys
from pathlib import Path

SYSTEM = ('Select a priority ordering of feature IDs for expensive reduced-model risk evaluation. '
          'The objective is to maximize correctable inversions of the initial ranking, not to predict causality. '
          'Only evaluated features can be moved, within contiguous evaluated blocks. '
          'Return only a JSON array containing every feature ID exactly once, most useful first. '
          'Do not assume the initial rankings or feature descriptions are correct.')


def prompts(packet, metadata, seed=61208):
    rng = random.Random(seed)
    names = [f['name'] for f in packet['features']]
    assert set(metadata['features']) == set(names)
    perm = rng.sample(names, len(names))
    ids = {name: f'F{i:02}' for i, name in enumerate(perm)}
    initial = [ids[name] for name in packet['initial']]
    features = {f['name']: f for f in packet['features']}
    common = {'initial_order': initial, 'model_reports': ['Ridge', 'additive spline', 'tree permutation'],
              'features': [{'id': ids[name], 'ranks': features[name]['ranks']} for name in perm],
              'n_fit': packet['n_fit'], 'n_diagnostic': packet['n_diagnostic']}
    stats = {'cheap_ranks': {ids[n]: features[n]['cheap_rank'] for n in perm},
             'adjacent_reverse_gaps': [{'above': ids[q['above']], 'below': ids[q['below']],
                                        'ridge_gap': q['cheap_reverse_gap']} for q in packet['pairs']]}
    semantics = {'target': metadata['target'], 'descriptions': {ids[n]: metadata['features'][n] for n in perm}}
    shift = rng.randrange(1, len(perm))
    wrong = {'target': metadata['target'], 'descriptions': {ids[n]: metadata['features'][perm[(i+shift)%len(perm)]] for i,n in enumerate(perm)}}
    arms = {'A': common, 'B': {**common, 'semantics': semantics}, 'C': {**common, 'statistics': stats},
            'D': {**common, 'statistics': stats, 'semantics': semantics}, 'E': {**common, 'statistics': stats, 'semantics': wrong}}
    # Nonsemantic fields identical; labels/target hidden in A and C; E permutes without fixed points.
    assert all({k:v for k,v in a.items() if k not in ('semantics','statistics')} == common for a in arms.values())
    assert arms['C']['statistics']==arms['D']['statistics']==arms['E']['statistics']
    assert all(semantics['descriptions'][ids[n]] != wrong['descriptions'][ids[n]] for n in perm), 'Descriptions must be distinct'
    return {'system': SYSTEM, 'arms': arms}, {v:k for k,v in ids.items()}


def validate(response, ids):
    a=json.loads(response)
    if not isinstance(a,list) or len(a)!=len(ids) or not all(isinstance(x,str) for x in a) or set(a)!=set(ids):
        raise ValueError('Expected a permutation of feature IDs')
    return a


def smoke(packet):
    metadata={'target':'placeholder outcome','features':{f['name']: 'placeholder '+f['name'] for f in packet['features']}}
    p, ids=prompts(packet,metadata)
    assert validate(json.dumps(list(ids)),ids)==list(ids)
    for bad in ('{}','[]',json.dumps(list(ids)[:-1]+[next(iter(ids))])):
        try:validate(bad,ids)
        except ValueError:pass
        else:raise AssertionError('accepted invalid output')
    for a in ('A','C'):
        assert 'semantics' not in p['arms'][a]
        assert all(name not in json.dumps(p['arms'][a]) for name in ids.values() if len(name)>2)
    return p


if __name__=='__main__':
    packets=json.loads(Path(sys.argv[1]).read_text())
    for name,packet in packets.items():
        smoke(packet)
        print(name,'five-arm prompt/response smoke PASS (placeholder metadata only)')

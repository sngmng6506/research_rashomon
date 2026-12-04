import json
import pathlib
import sys
import tempfile
import evaluate_llm as m

root=pathlib.Path(sys.argv[1]); ps,refs=m.load(root); checks=0
for t,r in refs.items():
    assert m.distance(r['baseline'],r['truth'])==r['metrics']['Borda'][0];checks+=1
    assert m.distance(r['truth'],r['truth'])==0;checks+=1
    assert m.distance(r['truth'][::-1],r['truth'])==45;checks+=1
for a in m.ARMS:
    with tempfile.TemporaryDirectory() as tmp:
        p=pathlib.Path(tmp); out=p/'input.jsonl';m.export(root,out,a); z=[json.loads(x) for x in out.read_text().splitlines()];assert len(z)==50 and all(v['arm']==a and set(v)=={'task','arm','input'} for v in z);checks+=1
        f=p/'resp.jsonl';f.write_text('');s=m.evaluate(root,f,a);assert s['missing_or_invalid']==50 and s['operational_Borda_fallback']['errors']==535 and s['valid_only_selection_biased']['tasks']==0;checks+=1
        rows=[{'task':t,'arm':a,'model':'UNIT_TEST_NOT_LLM','settings':'fixture only','raw':json.dumps([f'F{i:02d}' for i in r['truth']])} for t,r in refs.items()];f.write_text('\n'.join(map(json.dumps,rows)));s=m.evaluate(root,f,a);assert s['missing_or_invalid']==0 and s['operational_Borda_fallback']['errors']==0;checks+=1
        rows[0]['raw']='["F00"]';f.write_text('\n'.join(map(json.dumps,rows)));s=m.evaluate(root,f,a);assert s['missing_or_invalid']==1 and s['operational_Borda_fallback']['errors']==refs['T000']['metrics']['Borda'][0];checks+=1
        rows.append(rows[0]);f.write_text('\n'.join(map(json.dumps,rows)))
        try:m.evaluate(root,f,a)
        except ValueError:checks+=1
        else:raise AssertionError('duplicate accepted')
        rows.pop();rows[0]['model']='different';f.write_text('\n'.join(map(json.dumps,rows)))
        try:m.evaluate(root,f,a)
        except ValueError:checks+=1
        else:raise AssertionError('mixed config accepted')
print('checks',checks)

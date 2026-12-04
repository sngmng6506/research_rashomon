"""Exploratory reanalysis of RIA-7 at matched distinct-refit budgets."""
import itertools as it
import json
import sys
from pathlib import Path
from fractions import Fraction


def decode(order, selected, truth):
    # Keep unmeasured items fixed. Within each consecutive measured block,
    # every pair is known, so sorting can be implemented by certified swaps.
    out = list(order)
    for measured, run in it.groupby(range(len(order)), key=lambda k: order[k] in selected):
        pos = list(run)
        if measured:
            for k, v in zip(pos, sorted((order[k] for k in pos), key=truth.__getitem__)):
                out[k] = v
    return out


def error(order, truth):
    return sum(truth[i] > truth[j] for i, j in it.combinations(order, 2))


def select(pairs, priority, b):
    # A partially acquired pair is allowed: pay once per unique feature.
    return set(list(dict.fromkeys(v for k in priority for v in pairs[k]))[:b])


def check():
    checks=0
    order=list(range(5))
    for perm in it.permutations(order):
        truth={v:i for i,v in enumerate(perm)}
        for b in range(6):
            for sub in it.combinations(order,b):
                s=set(sub);out=decode(order,s,truth)
                assert all(out[i]==i for i in order if i not in s);checks+=1
                assert error(out,truth)<=error(order,truth);checks+=1
                # Compare with every permutation that does not cross fixed unmeasured positions.
                blocks=[list(run) for _,run in it.groupby(order,key=lambda i:i in s)]
                opts=[list(it.permutations(block)) if block[0] in s else [tuple(block)] for block in blocks]
                best=min(error([v for block in candidate for v in block],truth) for candidate in it.product(*opts))
                assert error(out,truth)==best;checks+=1
    print('decoder checks',checks)


def audit(root):
    packets=json.loads((root/'packets.json').read_text());results=json.loads((root/'results.json').read_text());choices=json.loads((root/'choices.json').read_text())
    totals={}
    for name,p in packets.items():
        order=p['initial'];pairs=[(q['above'],q['below']) for q in p['pairs']];truth={v:i for i,v in enumerate(results[name]['reference'])};e0=error(order,truth)
        methods={'llm':choices[name],**results[name]['baseline_orders']}
        for budget in (2,3,4):
            b=min(budget,len(order));gain=lambda s:e0-error(decode(order,s,truth),truth)
            random=[gain(set(s)) for s in it.combinations(order,b)]
            row={k:gain(select(pairs,v,b)) for k,v in methods.items()};row['random']=Fraction(sum(random),len(random));row['oracle']=max(random)
            assert all(len(select(pairs,v,b))==b for v in methods.values())
            print(name,budget,'actual budget',b,{k:float(v) for k,v in row.items()})
            for k,v in row.items():totals.setdefault(budget,{}).setdefault(k,[]).append(v)
    for b,rows in totals.items():print('total',b,{k:float(sum(v)) for k,v in rows.items()})


if __name__=='__main__':
    check();audit(Path(sys.argv[1]))

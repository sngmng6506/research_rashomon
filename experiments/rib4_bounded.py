import math,json

def partitions(n):
    if n==0:
        yield ();return
    for p in partitions(n-1):
        yield p+(max(p,default=-1)+1,)
        for j in range(max(p,default=-1)+1):yield p+(j,)

def signature(p,d):
    n=len(p); k=max(p)+1; counts=[p.count(j) for j in range(k)]
    H=-sum(c/n*math.log2(c/n) for c in counts)
    active=[]
    for i in range(d):
        adj=[set() for _ in counts]
        for x in range(n):adj[p[x]].add(p[x^(1<<i)])
        col={};mass=0
        for j in range(k):
            if j in col:continue
            col[j]=0;queue=[j];good=True
            for u in queue:
                for v in adj[u]:
                    if v not in col:col[v]=1-col[u];queue.append(v)
                    elif col[v]==col[u]:good=False
            if good:mass+=sum(counts[u] for u in queue)
        active.append(mass)
    return tuple(active),H

def h(p):return -p*math.log2(p)-(1-p)*math.log2(1-p) if 0<p<1 else 0.
def lb(a):
    return 1+(.5*min(1,h(2*a)+2*a) if a<=.5 else .5*min(2,1+h(2*a-1)+2*a-1))
out={}
for d in (2,3):
    n=2**d;best={};cnt=0
    for p in partitions(n):
        sig,H=signature(p,d);best[sig]=min(best.get(sig,math.inf),H);cnt+=1
    pairs=[(min(x+y for x,y in zip(a,b))/(2*n),1+(ha+hb)/2) for a,ha in best.items() for b,hb in best.items()]
    rows=[]
    for a in (.0625,.125,.25,.375,.5,.625,.75,.875,1):
        opt=min(r for q,r in pairs if q>=a)
        assert opt>=lb(a)-1e-10
        assert opt>=1+a-1e-10
        rows.append({'alpha':a,'lower':lb(a),'exact':opt})
    assert abs(rows[4]['exact']-1.5)<1e-10 and abs(rows[-1]['exact']-2)<1e-10
    out[d]={'partitions_per_fiber':cnt,'distinct_signatures':len(best),'rows':rows}
print(json.dumps(out,indent=2))

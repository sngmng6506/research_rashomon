from itertools import product, combinations
from fractions import Fraction as F

# Rank-relaxation feasibility: integer gaps/budgets, subset energy integer allocations.
def reachable(p,s,B):
    masks=[tuple(int(j in a) for j in range(p)) for k in range(min(p,s)+1) for a in combinations(range(p),k)]
    states={(0,)*p}
    for _ in range(B):
        states={tuple(x+y for x,y in zip(t,m)) for t in states for m in masks}
    return states

count=cases=0
for p in range(1,5):
 for s in range(1,p+1):
  for B in range(4):
   states=reachable(p,s,B)
   assert all(max(t)<=B and sum(t)<=s*B for t in states);count+=1
   for gaps in product(range(-1,5),repeat=p):
    costs=sorted(max(0,g) for g in gaps)
    formula=max(k for k in range(p+1) if (not k or costs[k-1]<=B) and sum(costs[:k])<=s*B)
    actual=max(sum(t>=g for t,g in zip(v,gaps)) for v in states)
    assert formula==actual;count+=1;cases+=1
    assert formula<=sum(g<=B for g in gaps);count+=1
    if s==p:
        assert formula==sum(g<=B for g in gaps);count+=1
# Constructed additive oracle scores, loose but valid risk cap; relaxation not full-data sharp.
r=[F(1),F(16,25),F(49,100),F(9,25)];B=F(4,5)
gaps=sorted(r[0]-x for x in r[1:])
assert all(g<=B for g in gaps);count+=1
assert gaps[0]+gaps[1]>B;count+=1
assert sum(gaps)<=3*B and max(gaps)<=B;count+=1
# Hodge projection lowers squared contrast error but raises expected pairwise sign errors.
truth=(F(1),F(1),F(-2)); raw=[(F(1),F(1),F(10)),(F(1),F(1),F(-14))]
proj=[tuple(v-sum(t)/3 for v in t) for t in raw]
assert tuple(sum(t[j] for t in raw)/2 for j in range(3))==truth;count+=1
assert all(sum(t)==0 for t in proj);count+=1
mse=lambda rows:sum(sum((x-y)**2 for x,y in zip(t,truth)) for t in rows)/2
err=lambda rows:sum(sum(x*y<=0 for x,y in zip(t,truth)) for t in rows)/F(6)
assert mse(raw)==144 and mse(proj)==96;count+=1
assert err(raw)==F(1,6) and err(proj)==F(1,2);count+=1
print('cases',cases,'checks',count,'gaps',gaps,'rank_upper_s1',2,'rank_upper_s3',4,'projection',mse(raw),mse(proj),err(raw),err(proj))

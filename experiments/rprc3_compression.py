import numpy as np
from itertools import combinations_with_replacement
count=cases=0
for n in range(1,7):
 for a in combinations_with_replacement(range(-2,3),n):
  B=np.diag(a); a=np.array(a)
  for t in range(3):
   pos=np.flatnonzero(a>t); neg=np.flatnonzero(a< -t); mid=np.flatnonzero(abs(a)<=t)
   k=max(len(pos),len(neg)); U=[]
   for i in mid: U.append(np.eye(n)[i])
   for i,j in zip(pos,neg):
    p,b=a[i],-a[j]; v=np.zeros(n);v[i]=np.sqrt(b/(p+b));v[j]=np.sqrt(p/(p+b));U.append(v)
   U=np.array(U).reshape(-1,n).T
   assert U.shape[1]==n-k;count+=1
   assert np.allclose(U.T@U,np.eye(n-k),atol=1e-12);count+=1
   M=U.T@B@U
   assert np.max(np.abs(np.linalg.eigvalsh(M)),initial=0)<=t+1e-12;count+=1
   for s in range(n+1):
    opt=0 if s==n else max(0,a[n-s-1],-a[s])
    assert (opt<=t)==(s>=k);count+=1
   cases+=1
B=np.array([[0,0,0,1],[0,1,0,0],[0,0,-1,0],[1,0,0,0]])
U=np.array([[0,0],[1/np.sqrt(2),0],[1/np.sqrt(2),0],[0,1]])
assert np.allclose(U.T@B@U,0);count+=1
B=np.diag([1,-1]); q=np.array([1.,-1.])/np.sqrt(2); Q=np.outer(q,q)
assert np.allclose(Q@B@Q,0);count+=1
assert np.isclose(np.sum((B-Q@B@Q)**2),2);count+=1
Q=np.diag([0,1]);assert np.isclose(np.sum((B-Q@B@Q)**2),1);count+=1
print(cases,count)

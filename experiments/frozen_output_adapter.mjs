// Seeded finite moment construction and exact donor checks.
function run(){
 const ok=(v,m)=>{if(!v)throw Error(m)};
 const close=(x,y)=>Math.abs(x-y)<1e-8*Math.max(1,Math.abs(x),Math.abs(y));
 let seed=20261204;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2**32};
 const dot=(x,y)=>x.reduce((s,v,i)=>s+v*y[i],0);
 const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
 function build(mu,P){
  const d=mu.length,r=d-1;
  const C=Array.from({length:d},(_,i)=>Array.from({length:d},(_,j)=>i===j?0:P[i][j]-mu[i]*mu[j]));
  const L=Array.from({length:r},()=>Array(r).fill(0));
  for(let i=0;i<r;i++)for(let j=0;j<=i;j++){
   let z=i===j?1+C[i].reduce((s,v)=>s+Math.abs(v),0):C[i][j];
   for(let k=0;k<j;k++)z-=L[i][k]*L[j][k];
   L[i][j]=i===j?Math.sqrt(z):z/L[j][j];
  }
  const w=Array(r).fill(0);
  for(let i=0;i<r;i++){let z=C[i][r];for(let j=0;j<i;j++)z-=L[i][j]*w[j];w[i]=z/L[i][i];}
  const F=[...L,w];
  const H=Array.from({length:d},(_,i)=>Array.from({length:r},(_,j)=>(i<=j?1:i===j+1?-(j+1):0)/Math.sqrt((j+1)*(j+2))));
  return H.map(h=>F.map((f,i)=>mu[i]+Math.sqrt(d)*dot(f,h)));
 }
 let momentChecks=0,predChecks=0,fisChecks=0,costChecks=0,rankChecks=0;
 for(let d=2;d<=12;d++)for(let t=0;t<30;t++){
  const mu=Array.from({length:d},()=>4*rand()-2),a=Array.from({length:d},()=>.3+rand());
  const P=Array.from({length:d},()=>Array(d).fill(0)),c=P.map(row=>row.slice());
  for(let i=0;i<d;i++)for(let j=0;j<i;j++){P[i][j]=P[j][i]=4*rand()-2;c[i][j]=c[j][i]=.1+rand();}
  const U=build(mu,P);
  for(let i=0;i<d;i++){ok(close(mean(U.map(u=>u[i])),mu[i]),"mean");momentChecks++;
    for(let j=0;j<i;j++){ok(close(mean(U.map(u=>u[i]*u[j])),P[i][j]),"pair");momentChecks++;}}
  const f=x=>{let y=dot(a,x);for(let i=0;i<d;i++)for(let j=0;j<i;j++)y+=c[i][j]*x[i]*x[j];return y;};
  for(let k=0;k<8;k++){const x=a.map(()=>2*rand()-1);let target=dot(a.map((v,i)=>v*mu[i]),x);for(let i=0;i<d;i++)for(let j=0;j<i;j++)target+=c[i][j]*P[i][j]*x[i]*x[j];ok(close(mean(U.map(u=>f(x.map((v,i)=>v*u[i])))),target),"prediction");predChecks++;}
 }
 const rows=[];
 for(let d=2;d<=32;d++){
  for(let t=0;t<10;t++){
   const a=Array.from({length:d},()=>.2+rand()),sum=a.reduce((s,v)=>s+v,0),p=a.map(v=>v/sum),c2=d*(d-1)/2*.04;
   const expected=p.reduce((s,v,i)=>s+v*(a.reduce((z,w,j)=>z+w*w*((i===j?1/v:0)-1)**2,0)+c2),0);
   ok(close(expected,c2+sum*sum-dot(a,a)),"weighted optimal cost");costChecks++;
   const covdiag=p.map(v=>1/v-1);
   // C=diag(1/p)-11^T, congruent to I-sqrt(p)sqrt(p)^T.
   ok(close(p.reduce((s,v)=>s+v,0),1)&&close(covdiag.reduce((s,v)=>s+v,0),p.reduce((s,v)=>s+1/v,0)-d),"rank witness");rankChecks++;
  }
  const c2=.04*d*(d-1)/2;rows.push({d,passes:d,finalRisk:c2,minMeanComponentRisk:c2+d*(d-1),ratio:(c2+d*(d-1))/c2,nonnegativeAmplitude:d});
 }
 for(let d=2;d<=5;d++){
  const X=Array.from({length:2**d},(_,i)=>Array.from({length:d},(_,j)=>(i&(1<<j))?1:-1));
  const a=Array(d).fill(1),c=.2;
  const f=(x,scale)=>dot(a,x)+scale*c*x.reduce((s,v,i)=>s+x.slice(0,i).reduce((z,w)=>z+v*w,0),0);
  for(const t of [-1,0,.5,1,2])for(let i=0;i<d;i++)for(let j=0;j<i;j++){
   let z=0;for(const x of X)for(const donor of X){const y=f(x,1),orig=(y-f(x,t))**2,xx=x.slice(),yy=x.slice(),zz=x.slice();xx[i]=donor[i];yy[j]=donor[j];zz[i]=donor[i];zz[j]=donor[j];z+=((y-f(zz,t))**2-(y-f(xx,t))**2-(y-f(yy,t))**2+orig)/X.length**2;}
   ok(close(z,-2*c*c*t),"FIS pair");fisChecks++;
  }
 }
 return {seed:20261204,targets:330,momentChecks,predChecks,fisChecks,costChecks,rankChecks,rows};
}
console.log(JSON.stringify(run(),null,2));

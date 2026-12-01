// Deterministic finite-population geometry checks; no statistical coverage or ML benchmark.
function run(){
 const ok=(b,m)=>{if(!b)throw Error(m)};
 const close=(a,b,t=1e-8)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b));
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
 const permutations=a=>a.length===0?[[]]:a.flatMap((x,i)=>permutations(a.filter((_,j)=>i!==j)).map(t=>[x,...t]));
 function solve(A,b){
   const M=A.map((r,i)=>[...r,b[i]]),n=b.length;
   for(let j=0;j<n;j++){
     let k=j;for(let i=j+1;i<n;i++)if(Math.abs(M[i][j])>Math.abs(M[k][j]))k=i;
     if(Math.abs(M[k][j])<1e-12)return null;
     [M[k],M[j]]=[M[j],M[k]];const x=M[j][j];M[j]=M[j].map(t=>t/x);
     for(let i=0;i<n;i++)if(i!==j){const c=M[i][j];M[i]=M[i].map((t,l)=>t-c*M[j][l]);}
   }return M.map(r=>r[n]);
 }
 function qp(b,K){
   const n=b.length;
   for(let mask=0;mask<2**n;mask++){
     const I=b.map((_,i)=>i).filter(i=>mask&(1<<i)),l=Array(n).fill(0);
     const z=solve(I.map(i=>I.map(j=>K[i][j])),I.map(i=>b[i]));
     if(z===null)continue;I.forEach((i,k)=>l[i]=z[k]);
     if(l.some(v=>v< -1e-9))continue;
     const residual=b.map((v,i)=>v-dot(K[i],l));
     if(residual.some(v=>v>1e-8))continue;
     const q=dot(b,l),k=dot(l,K.map(row=>dot(row,l)));
     ok(close(q,k)&&q>=-1e-8,"KKT");
     return {l,q:Math.max(0,q)};
   }throw Error("no active set");
 }
 let independent=0,dependent=0,adjacent=0,witness=0;
 // Independent Rademachers: half-PFI scores y_i=a_i+sqrt(a_i) h_i.
 for(let d=3;d<=6;d++){
   const a=Array.from({length:d},(_,i)=>d-i+.25);
   for(const order of permutations(Array.from({length:d},(_,i)=>i))){
     // desired descending importance. Projection by weighted isotonic regression.
     const blocks=[];
     for(const i of order){
       blocks.push({ids:[i],w:1/a[i],sum:1});
       while(blocks.length>1&&blocks.at(-2).sum/blocks.at(-2).w<blocks.at(-1).sum/blocks.at(-1).w){
         const r=blocks.pop(),l=blocks.pop();blocks.push({ids:[...l.ids,...r.ids],w:l.w+r.w,sum:l.sum+r.sum});
       }
     }
     const y=Array(d);for(const B of blocks)for(const i of B.ids)y[i]=B.sum/B.w;
     const loss=y.reduce((s,v,i)=>s+(v-a[i])**2/a[i],0);
     const D=order.slice(1).map((j,t)=>a.map((v,i)=>(i===j?1:i===order[t]?-1:0)*Math.sqrt(v)));
     const b=order.slice(1).map((j,t)=>a[j]-a[order[t]]);
     const K=D.map(x=>D.map(y=>dot(x,y)));
     const {q}=qp(b,K);
     ok(close(loss,q),"PAVA vs dual");independent++;
   }
 }
 let seed=20261201;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2**32;};
 for(let d=3;d<=5;d++)for(let trial=0;trial<12;trial++){
   const N=2**d;let p=Array.from({length:N},()=>.1+rnd());const z=p.reduce((s,x)=>s+x,0);p=p.map(x=>x/z);
   const m=p.map(()=>2*rnd()-1),ip=(a,b)=>a.reduce((s,x,i)=>s+p[i]*x*b[i],0),sub=(a,b)=>a.map((v,i)=>v-b[i]);
   const u=Array.from({length:d},(_,j)=>m.map((v,i)=>{const k=i^(1<<j);return (p[i]*v+p[k]*m[k])/(p[i]+p[k]);}));
   const c=u.map(x=>ip(x,x)),sort=c.map((_,i)=>i).sort((i,j)=>c[i]-c[j]);
   let amin=Infinity,allmin=Infinity;
   for(let i=0;i<d;i++)for(let j=i+1;j<d;j++){
     const D=sub(u[sort[j]],u[sort[i]]),q=(c[sort[j]]-c[sort[i]])**2/ip(D,D);
     allmin=Math.min(allmin,q);if(j===i+1)amin=Math.min(amin,q);
   }
   ok(close(amin,allmin),"adjacent exact threshold");adjacent++;
   const orders=[sort.slice().reverse(),...Array.from({length:4},()=>sort.map(i=>[rnd(),i]).sort((a,b)=>a[0]-b[0]).map(z=>z[1]))];
   for(const o of orders){
     const D=o.slice(1).map((j,t)=>sub(u[o[t]],u[j])),b=o.slice(1).map((j,t)=>c[o[t]]-c[j]);
     const K=D.map(x=>D.map(y=>ip(x,y)));
     const {l,q}=qp(b,K);
     const h=m.map((_,x)=>-l.reduce((s,v,i)=>s+v*D[i][x],0)),f=m.map((v,i)=>v+h[i]);
     ok(close(ip(h,h),q),"primal distance");
     const I=u.map((v,j)=>{
       const res=m.reduce((s,y,x)=>s+p[x]*(y-f[x])**2,0);
       return m.reduce((s,y,x)=>{const k=x^(1<<j);return s+p[x]*(p[x]*(y-f[x])**2+p[k]*(y-f[k])**2)/(p[x]+p[k]);},0)-res;
     });
     for(let i=0;i<d-1;i++)ok(I[o[i]]>=I[o[i+1]]-1e-8,"direct PFI feasible");
     if(q>1e-10)ok(close(dot(l,b)**2/dot(l,K.map(row=>dot(row,l))),q),"dual ratio");
     dependent++;
   }
 }
 const a=[4,3,1],K=[[4,-3],[-3,7]],b=[2,1],sol=qp(b,K);
 ok(close(sol.q,44/19)&&close(sol.l[0],17/19)&&close(sol.l[1],10/19),"explicit joint reversal");
 ok(Math.max(1/7,1,9/5)<2&&sol.q>2,"pairwise vs joint");witness++;
 for(let d=2;d<=40;d+=2){
   const a=Array.from({length:d},(_,i)=>i<d/2?4:1);
   const t=d/a.reduce((s,x)=>s+1/x,0),v=a.reduce((s,x)=>s+(x-t)**2/x,0);
   ok(close(v,.9*d)&&close(v/(9/5),d/2),"linear cost gap");witness++;
 }
 return {independent,dependent,adjacent,witness};
}
console.log('PASS',run());

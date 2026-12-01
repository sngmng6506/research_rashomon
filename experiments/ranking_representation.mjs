// Deterministic finite-dimensional ranking and support-function checks; not empirical coverage.
function run(){
 const ok=(b,m)=>{if(!b)throw Error(m)};
 const close=(a,b,t=1e-9)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b));
 const pop=x=>{let k=0;while(x){x&=x-1;k++}return k;};
 const pool=a=>{let blocks=[];for(const x of a){blocks.push({n:1,w:1/x,ss:x});while(blocks.length>1&&blocks.at(-2).n/blocks.at(-2).w>blocks.at(-1).n/blocks.at(-1).w){const b=blocks.pop(),c=blocks.pop();blocks.push({n:b.n+c.n,w:b.w+c.w,ss:b.ss+c.ss});}}return blocks.reduce((s,b)=>s+b.ss-b.n*b.n/b.w,0);};
 let sharp=0,patterns=0,clauses=0,support=0;
 for(let d=3;d<=40;d++){
  const a=Array.from({length:d},(_,i)=>d-i+.25),full=pool(a);
  for(let j=1;j<d;j++) {ok(pool(a.slice(0,j))+pool(a.slice(j))<full-1e-10,"every adjacent constraint necessary");sharp++;}
 }
 for(let m=2;m<=10;m++){
  const pairs=Array.from({length:m},(_,j)=>{const L=100*(j+1)**2,H=L+(1+Math.sqrt(1+8*L))/2;return {L,H};});
  for(let i=1;i<m;i++)ok(pairs[i-1].H<pairs[i].L,"separated pairs");
  for(const {L,H} of pairs)ok(close((H-L)**2/(H+L),1),"equal cost");
  const k=Math.ceil(m/2),eps=k-.5;
  let count=0;
  for(let mask=0;mask<2**m;mask++){
   const a=pairs.slice().reverse().flatMap(({L,H},i)=>(mask&(1<<(m-1-i)))?[H,L]:[L,H]);
   // pool imposes ascending score; reverse block sequence to ascending index
   const ordered=[];for(let i=0;i<m;i++)ordered.push(...((mask&(1<<i))?[pairs[i].H,pairs[i].L]:[pairs[i].L,pairs[i].H]));
   const cost=pool(ordered);
   ok(close(cost,pop(mask),1e-7),"independent block order cost");
   ok((cost<eps)===(pop(mask)<k),"rank feasibility");
   if(pop(mask)===k){count++;for(let j=0;j<m;j++)if(mask&(1<<j)){ok(pop(mask^(1<<j))<k,"minimal forbidden");clauses++;}}
   patterns++;
  }
  let bin=1;for(let i=1;i<=k;i++)bin=bin*(m-i+1)/i;
  ok(close(count,bin),"binomial obstruction");
 }
 let state=123456;const rand=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/2**32};
 for(let t=0;t<100;t++){
   const d=5,N=16;const U=Array.from({length:d},()=>Array.from({length:N},()=>rand()*2-1));
   const V=U.map(a=>a.map(x=>Math.max(-1,Math.min(1,x+.3*(rand()-.5)))));
   const p=Array(N).fill(1/N),q=p.map(x=>x*(.5+rand()));const z=q.reduce((a,b)=>a+b,0);for(let i=0;i<N;i++)q[i]/=z;
   const dot=(p,a,b)=>p.reduce((s,x,i)=>s+x*a[i]*b[i],0),norm=(p,a)=>Math.sqrt(dot(p,a,a));
   const e=Math.max(...U.map((a,j)=>norm(p,a.map((x,i)=>x-V[j][i]))));
   const G=V.map(a=>V.map(b=>dot(p,a,b))),Gh=V.map(a=>V.map(b=>dot(q,a,b)));
   const g=Math.max(...G.flatMap((row,i)=>row.map((x,j)=>Math.abs(x-Gh[i][j]))));
   const c=U.map(a=>dot(p,a,a)),ch=V.map(a=>dot(q,a,a)),dc=Math.max(...c.map((x,i)=>Math.abs(x-ch[i])));
   for(let k=0;k<30;k++){
     const w=Array.from({length:d},()=>rand()-.5);const l=w.reduce((s,x)=>s+Math.abs(x),0);for(let i=0;i<d;i++)w[i]/=l;
     const combine=M=>Array.from({length:N},(_,i)=>w.reduce((s,x,j)=>s+x*M[j][i],0));
     const r=norm(p,combine(U)),rh=norm(q,combine(V)),eps=rand()*2;
     ok(Math.abs(r-rh)<=e+Math.sqrt(g)+1e-10,"norm bound");
     const h=w.reduce((s,x,j)=>s+x*c[j],0)+Math.sqrt(eps)*r,hh=w.reduce((s,x,j)=>s+x*ch[j],0)+Math.sqrt(eps)*rh;
     ok(Math.abs(h-hh)<=dc+Math.sqrt(eps)*(e+Math.sqrt(g))+1e-10,"support bound");support++;
   }
 }
 return {sharp,patterns,clauses,support};
}
console.log('PASS',run());

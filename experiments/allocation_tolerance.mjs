// Exact finite-vector population checks (floating arithmetic), no ML benchmark.
function run(){
 const ok=(x,m)=>{if(!x)throw Error(m)};
 const pop=x=>{let n=0;while(x){x&=x-1;n++}return n;};
 const close=(a,b)=>Math.abs(a-b)<=1e-10*Math.max(1,Math.abs(a),Math.abs(b));
 const kl=(m,q)=>m*Math.log(m/q)+(1-m)*Math.log((1-m)/(1-q));
 function cost(m,S){
  let l=0,r=1;
  for(let t=0;t<80;t++){
   const a=(l+r)/2;let g=0;for(let i=0;i<m.length;i++)g+=S.includes(i)?Math.max(0,a-m[i]):Math.min(0,a-m[i]);
   if(g>0)r=a;else l=a;
  }
  const a=(l+r)/2,q=m.map((x,i)=>S.includes(i)?Math.max(x,a):Math.min(x,a));
  return {sq:q.reduce((s,x,i)=>s+(x-m[i])**2,0)/m.length,log:q.reduce((s,x,i)=>s+kl(m[i],x),0)/m.length,q};
 }
 let seed=20261203; const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed+.5)/2**32;};
 let cases=0,pairs=0;const rows=[];
 for(let N=3;N<=9;N++)for(let t=0;t<15;t++){
  const m=Array.from({length:N},()=>.1+.8*rnd());
  const order=m.map((_,i)=>i).sort((i,j)=>m[j]-m[i]);
  for(let k=1;k<N;k++){
   const T=order.slice(0,k),tau=(m[order[k-1]]+m[order[k]])/2;
   for(let mask=0;mask<2**N;mask++)if(pop(mask)===k){
    const S=Array.from({length:N},(_,i)=>i).filter(i=>mask&(1<<i)),r=T.filter(i=>!S.includes(i)).length;
    const D=(T.reduce((s,i)=>s+m[i],0)-S.reduce((s,i)=>s+m[i],0))/N;
    const {sq,q}=cost(m,S);ok(D>=-1e-10,"regret");
    ok(sq<=Math.min(N*D*D,D)+1e-10,"coverage");
    ok(D*D<=2*r*sq/N+1e-10,"soundness");
    ok(Math.min(...S.map(i=>q[i]))>=Math.max(...m.map((_,i)=>i).filter(i=>!S.includes(i)).map(i=>q[i]))-1e-10,"weak allocation");
    const q1=m.map((x,i)=>S.includes(i)?Math.max(x,tau):Math.min(x,tau));
    ok(close(q1.reduce((s,x,i)=>s+Math.abs(x-m[i]),0)/N,D),"oracle L1 equality");
    cases++;
   }
  }
 }
 for(const r of [5,10,25,100,400]){
   const a=.4,b=a/(2*Math.sqrt(r)),N=2*(r+1);
   const gaps=[a,...Array(r).fill(b)],m=gaps.flatMap(g=>[.5+g/2,.5-g/2]);
   const good=[1,...Array.from({length:r},(_,i)=>2*(i+1))],bad=[0,...Array.from({length:r},(_,i)=>2*(i+1)+1)];
   const G=cost(m,good),B=cost(m,bad);
   const dg=a/N,db=r*b/N;
   ok(close(G.sq,a*a/(2*N))&&close(B.sq,r*b*b/(2*N)),"pair formula");
   ok(B.sq<G.sq&&B.log<G.log&&db>dg,"inversion both proper losses");
   // Strict allocation via arbitrarily small movement of all ties.
   const strict=B.q.map((q,i)=>q+(bad.includes(i)?1e-8:-1e-8));
   ok(Math.min(...bad.map(i=>strict[i]))>Math.max(...good.filter(i=>!bad.includes(i)).map(i=>strict[i])),"strict subset check");
   ok(Math.min(...bad.map(i=>strict[i]))>Math.max(...m.map((_,i)=>i).filter(i=>!bad.includes(i)).map(i=>strict[i])),"strict allocation");
   ok(strict.reduce((s,x,i)=>s+(x-m[i])**2,0)/N<G.sq,"strict below required budget");
   rows.push({N,k:r+1,delta:dg,badRegret:db,ratio:db/dg,goodSq:G.sq,badSq:B.sq,goodLog:G.log,badLog:B.log});pairs++;
 }
 return {cases,pairs,rows};
}
console.log(JSON.stringify(run(),null,2));

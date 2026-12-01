// Exhaustive finite-support risk and minimax graph checks.
function run(){
 const ok=(x,m)=>{if(!x)throw Error(m)},close=(a,b)=>Math.abs(a-b)<1e-9;
 const pop=x=>{let n=0;while(x){x&=x-1;n++}return n};
 let risks=0,barriers=0,slack=0;
 for(let k=2;k<=6;k++)for(const delta of [.001,.05,.25,.8]){
  const mask=(1<<k)-1,full=(1<<(2*k))-1;
  const R=(a,b)=>1/(1+a/(k+delta-a)+b/(k+delta-b));
  const risk=s=>R(pop(s&mask),pop(s>>k));
  const opt=delta/(k+delta);
  for(let s=0;s<=full;s++)if(pop(s)<=k){ok(risk(s)>=opt-1e-10,"k sparse optimum");risks++}
  for(let q=k;q<=2*k;q++){
   const nodes=Array.from({length:full+1},(_,s)=>s).filter(s=>pop(s)===q);
   // Minimax Dijkstra on single-swap maximal-support graph.
   const dist=new Map(nodes.map(s=>[s,(s&mask)===mask?opt:Infinity])),used=new Set();
   let best=Infinity;
   for(let t=0;t<nodes.length;t++){
    let s=-1,v=Infinity;for(const u of nodes)if(!used.has(u)&&dist.get(u)<v){s=u;v=dist.get(u)}
    if(s<0)break;used.add(s);
    if((s>>k)===mask){best=v;break;}
    for(let a=0;a<2*k;a++)if(s&(1<<a))for(let b=0;b<2*k;b++)if(!(s&(1<<b))){
      const j=s^(1<<a)^(1<<b),z=Math.max(v,risk(s&j));if(z<dist.get(j))dist.set(j,z);
    }
   }
   const exact=q===2*k?opt:R(Math.floor((q-1)/2),Math.ceil((q-1)/2));
   ok(close(best,exact),"minimax support graph");barriers++;
   if(q<2*k){ok(exact>opt,"positive barrier");slack++}
  }
 }
 return {risks,barriers,slack};
}
console.log('PASS',run());

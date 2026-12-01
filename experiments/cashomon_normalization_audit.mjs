// Exact population donor enumeration; reproduces only the arithmetic of max normalization, not R/iml.
function run(){
 const check=(v,m)=>{if(!v)throw Error(m)},near=(a,b)=>Math.abs(a-b)<1e-10*Math.max(1,Math.abs(a),Math.abs(b));
 const rows=[];
 for(const kind of ["brier","rmse"]){
  const atoms=[];
  for(const x of [-1,1])for(const z of [-1,1]){
   const m=kind==="brier"?.5+.03*x+.015*z:.5*x+.25*z;
   for(const y of kind==="brier"?[0,1]:[m-10,m+10])atoms.push({x:[x,z],y,m,p:kind==="brier"?(y===1?m:1-m)/4:1/8});
  }
  const base=kind==="brier"?.5:0;
  const m=x=>kind==="brier"?.5+.03*x[0]+.015*x[1]:.5*x[0]+.25*x[1];
  const risk=(f,j)=>atoms.reduce((s,a)=>s+a.p*(j===undefined?(a.y-f(a.x))**2:atoms.reduce((q,b)=>{const x=a.x.slice();x[j]=b.x[j];return q+b.p*(a.y-f(x))**2},0)),0);
  const loss=x=>kind==="rmse"?Math.sqrt(x):x,optimal=loss(risk(m));
  for(const [caseName,f] of [["positive",m],["negative",x=>base-.5*(m(x)-base)],["zero",()=>base],["zero_max",x=>base-.5*(m([x[0],0])-base)]]){
   const L=loss(risk(f)),scores=[0,1].map(j=>loss(risk(f,j))-L);
   // Exact zero in theory; round tiny floating residuals only before normalization.
   const p=scores.map(x=>Math.abs(x)<1e-12?0:x),max=Math.max(...p);
   const old=p.map(x=>x/max),M=Math.max(...p.map(Math.abs)),safe=M===0?p.slice():p.map(x=>x/M);
   check(L<=1.05*optimal+1e-12,"risk");
   if(caseName==="negative"){check(p[0]<p[1]&&p[1]<0&&old[0]>old[1],"reversal");check(safe[0]<safe[1],"safe order");}
   if(caseName==="positive")check(p[0]>p[1]&&old[0]>old[1]&&near(old[0],1),"positive");
   if(caseName==="zero")check(old.every(Number.isNaN)&&safe.every(x=>x===0),"zero");
   if(caseName==="zero_max")check(p[0]<0&&p[1]===0&&!old.every(Number.isFinite),"zero max");
   rows.push({kind,case:caseName,optimal,loss:L,relativeExcess:(L-optimal)/optimal,pfi:p,old:old.map(x=>Number.isFinite(x)?x:String(x)),safe});
  }
 }
 let seed=20261201,checks=0;const rng=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2**32};
 for(let k=0;k<1000;k++){const p=Array.from({length:2+k%15},()=>2*rng()-1),M=Math.max(...p.map(Math.abs));const q=M===0?p:p.map(x=>x/M);for(let i=0;i<p.length;i++)for(let j=i+1;j<p.length;j++){check(Math.sign(p[i]-p[j])===Math.sign(q[i]-q[j]),"safe pair");checks++}}
 return {rows,checks};
}
console.log(JSON.stringify(run(),null,2));

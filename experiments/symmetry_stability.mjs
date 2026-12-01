// Deterministic orbit and symmetry algebra checks; seeded simplex samples are inequality diagnostics, not learning performance.
function run(){
 const ok=(b,m)=>{if(!b)throw Error(m)}, close=(a,b)=>Math.abs(a-b)<1e-9*Math.max(1,Math.abs(a),Math.abs(b));
 let symmetry=0,frontier=0,tv=0,gaussian=0;
 const choose=(n,k)=>{let z=1;for(let i=1;i<=k;i++)z=z*(n-i+1)/i;return Math.round(z);};
 let state=20261201;const rnd=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/2**32;};
 for(let d=2;d<=10;d++)for(let k=1;k<d;k++){
  const S=Array.from({length:2**d},(_,i)=>i).filter(i=>i.toString(2).replace(/0/g,"").length===k),M=S.length;
  ok(M===choose(d,k),"count");
  let p=S.map(()=>rnd());const z=p.reduce((a,b)=>a+b,0);p=p.map(x=>x/z);
  const c=p.reduce((a,b)=>a+b*b,0),loss=p.reduce((a,b)=>a+(b-1/M)**2,0);
  ok(close(c,1/M+loss),"collision decomposition");
  const marg=Array.from({length:d},(_,j)=>S.filter(s=>s&(1<<j)).length/M);
  ok(marg.every(v=>close(v,k/d))&&close(marg.reduce((a,b)=>a+b*b,0),k*k/d),"overlap");
  symmetry++;
  for(const sigma of [.001,.01,.1,1]){
   const R=sigma/(k+sigma),distance=2*sigma*Math.min(k,d-k)/(k+sigma)**2;
   ok(R>0&&distance>=0,"full rank Gaussian risk");
   const beta=1/(k+sigma);
   const h=Array(d).fill(0);for(let j=0;j<k;j++)h[j]+=beta;for(let j=d-k;j<d;j++)h[j]-=beta;
   ok(close(h.reduce((a,b)=>a+b,0)**2+sigma*h.reduce((a,b)=>a+b*b,0),distance),"predictive distance");
   gaussian++;
  }
 }
 for(const m of [2,3,6,10,20,100])for(const frac of [0,.01,.1,.25,.5,.9,1]){
  const delta=(1-1/m)*frac, k=Math.floor(m*delta+1e-10),rem=Math.max(0,delta-k/m);
  const p=Array(m).fill(1/m);p[0]+=delta;for(let i=1;i<=k;i++)p[i]=0;if(k+1<m)p[k+1]-=rem;
  const exact=1/m+delta*delta+k/(m*m)+rem*rem;
  ok(close(p.reduce((a,b)=>a+b,0),1)&&close(p.reduce((a,b)=>a+b*b,0),exact),"TV extremum");
  for(let i=0;i<30;i++){let q=Array(m).fill(1/m),left=delta;for(let j=0;j<20&&left>0;j++){let a=Math.floor(rnd()*m),b=Math.floor(rnd()*m);if(a===b)continue;let s=Math.min(left,q[a],rnd()*delta);q[a]-=s;q[b]+=s;left-=s;}ok(q.reduce((a,b)=>a+b*b,0)<=exact+1e-9,"TV upper");}
  tv++;
 }
 // Orbit probabilities: group split into two blocks of sizes 4 and 5, k=3.
 // each orbit indexed by number selected from first group.
 const sizes=[10,40,30,4]; // corrected below from choose(4,j)*choose(5,3-j)
 for(let j=0;j<4;j++)sizes[j]=choose(4,j)*choose(5,3-j);
 for(let g=1;g<15;g++)for(const alpha of [0,.05,.2,.5,.9,1]){
  const G=sizes.map((_,j)=>j).filter(j=>g&(1<<j)),B=sizes.map((_,j)=>j).filter(j=>!(g&(1<<j)));
  const mg=Math.min(...G.map(j=>sizes[j])),mb=Math.min(...B.map(j=>sizes[j]));
  const cap=B.length?Math.max(1/mg,(1-alpha)**2/mg+alpha**2/mb):1/mg;
  for(let it=0;it<100;it++){const t=B.length?alpha*rnd():0;let q=Array(4).fill(0),a=G.map(()=>rnd()),b=B.map(()=>rnd());let za=a.reduce((a,b)=>a+b,0),zb=b.reduce((a,b)=>a+b,0);G.forEach((j,i)=>q[j]=(1-t)*a[i]/za);B.forEach((j,i)=>q[j]=t*b[i]/zb);ok(q.reduce((s,v,j)=>s+v*v/sizes[j],0)<=cap+1e-9,"orbit fidelity cap");frontier++;}
 }
 return {symmetry,gaussian,tv,frontier};
}
console.log('PASS',run());

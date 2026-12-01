// Reproducible finite-sample radius comparisons and seeded oracle norm diagnostic.
function run(){
 const ok=(x,m)=>{if(!x)throw Error(m)};
 let algebra=0,lower=0,configs=0,trials=0,directions=0,violations=0;
 for(const n of [1,2,10,100,10000])for(const t of [.1,1,5,20])for(const z of [0,.0001,.1,.5,1]){
   const a=Math.sqrt(2*t/n),b=2*t/(3*n);
   for(const y2 of [Math.max(0,z*z-a*z-b),z*z,Math.min(1,z*z+a*z+b)]){
     ok(Math.abs(Math.sqrt(y2)-z)<=3*Math.sqrt(t/n)+1e-12,"Bernstein to norm");algebra++;
   }
 }
 for(const n of [1,2,10,100,10000,1000000]){
   const p0=1/(16*n),p1=1/(4*n);
   ok(Math.abs(Math.sqrt(p1)-Math.sqrt(p0)-1/(4*Math.sqrt(n)))<1e-12,"norm gap");
   ok(n*(p1-p0)<=3/16+1e-12,"TV bound");
   const m=p=>2*(p-Math.sqrt(p));
   ok(Math.abs(m(p1)-m(p0))>=1/(8*Math.sqrt(n))-1e-12,"margin lower");lower++;
 }
 const alpha=.05;
 const rows=[];
 for(const n of [10000,100000,1000000,10000000])for(const r of [1,2,4,8]){
   const d=100,entry=Math.pow(2*Math.log(8*d*d/alpha)/n,.25);
   const direct=(3*Math.sqrt(Math.log(4/alpha)+r*Math.log(1+2*Math.sqrt(n)))+2)/Math.sqrt(n);
   rows.push({n,r,entry,direct,hybrid:Math.min(entry,direct)});configs++;
 }
 // Actual repeated draws, oracle known. X1,X2 independent Rademachers, Y=.4X1+.3X2,
 // other features independent and irrelevant. u1=.3X2, u2=.4X1, u3...=Y.
 // Norms for arbitrary sum-zero contrasts are norms of two main-effect combinations.
 // Evaluate a deterministic grid of 2d coefficients (w1,w2), w3=-w1-w2;
 // ||w||1<=1. Exact max over the grid is a diagnostic only.
 let seed=20261201;const rng=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2**32};
 const grid=[];
 for(let i=-20;i<=20;i++)for(let j=-20;j<=20;j++){let a=i/20,b=j/20;if(Math.abs(a)+Math.abs(b)+Math.abs(a+b)<=1+1e-12)grid.push([-.4*a,-.3*b]);}
 const sims=[];
 for(const n of [64,256,1024,4096]){
   const rad=(3*Math.sqrt(Math.log(4/alpha)+2*Math.log(1+2*Math.sqrt(n)))+2)/Math.sqrt(n);
   let avg=0,max=0,fail=0;
   for(let t=0;t<200;t++){
     let corr=0;for(let i=0;i<n;i++)corr+=rng()<.5?-1:1;corr/=n;
     let worst=0;for(const [a,b] of grid){
       const z=Math.sqrt(a*a+b*b),zh=Math.sqrt(Math.max(0,a*a+b*b+2*a*b*corr));
       worst=Math.max(worst,Math.abs(z-zh));directions++;
     }
     if(worst>rad+1e-12){fail++;violations++;}
     avg+=worst;max=Math.max(max,worst);trials++;
   }
   sims.push({n,meanGridError:avg/200,maxGridError:max,conservativeBound:rad,violations:fail});
 }
 return {algebra,lower,configs,trials,directions,violations,rows,sims};
}
console.log(JSON.stringify(run(),null,2));

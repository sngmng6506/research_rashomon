// Locked protocol: research/SYMMETRY_AUDIT_PROTOCOL.md
function run(){
 const d=8,k=2,R=200,ns=[64,512,4096],methods=["best_subset","forward","tolerance_first","fixed_first"],noise=.1;
 let state=20261202,spare=null;const rng=()=>{state=(Math.imul(1664525,state)+1013904223)>>>0;return (state+.5)/4294967296};
 function normal(){if(spare!==null){const v=spare;spare=null;return v;}const a=Math.sqrt(-2*Math.log(rng())),b=2*Math.PI*rng();spare=a*Math.sin(b);return a*Math.cos(b)}
 function perm(){const a=Array.from({length:d},(_,i)=>i);for(let g=0;g<2;g++)for(let i=3;i>0;i--){const j=Math.floor(rng()*(i+1)),u=4*g+i,v=4*g+j;[a[u],a[v]]=[a[v],a[u]];}return a;}
 const identity=Array.from({length:d},(_,i)=>i);
 const check=(v,msg)=>{if(!v)throw Error(msg)};
 function sample(n,delta){const G=Array.from({length:d},()=>Array(d).fill(0)),b=Array(d).fill(0),x=Array(d);for(let t=0;t<n;t++){const z0=normal(),z1=normal(),y=z0+z1+Math.sqrt(noise)*normal();for(let i=0;i<d;i++){x[i]=(i<4?z0:z1)+Math.sqrt(delta[i])*normal();b[i]+=x[i]*y;}for(let i=0;i<d;i++)for(let j=0;j<=i;j++)G[i][j]+=x[i]*x[j];}for(let i=0;i<d;i++){b[i]/=n;for(let j=0;j<=i;j++)G[j][i]=G[i][j]/=n;}return {G,b};}
 function fit(G,b,i,j){const a=G[i][i],c=G[j][j],t=G[i][j],det=a*c-t*t;check(det>0,"SPD sample");const u=(c*b[i]-t*b[j])/det,v=(a*b[j]-t*b[i])/det;return {i,j,u,v,gain:u*b[i]+v*b[j],mask:(1<<i)|(1<<j)};}
 function select(G,b,order){const pairs=[];for(let a=0;a<d;a++)for(let c=a+1;c<d;c++)pairs.push(fit(G,b,order[a],order[c]));const best=pairs.reduce((a,b)=>b.gain>a.gain?b:a);const first=order.reduce((a,j)=>b[j]**2/G[j][j]>b[a]**2/G[a][a]?j:a);const forward=pairs.filter(p=>p.i===first||p.j===first).reduce((a,b)=>b.gain>a.gain?b:a);return {best_subset:best,forward,tolerance_first:pairs.find(p=>p.gain>=best.gain-.02-1e-12),fixed_first:fit(G,b,order[0],order[4])};}
 const optRisk=(i,j,delta)=>{let a=0,b=0;for(const l of [i,j]){if(l<4)a+=1/delta[l];else b+=1/delta[l];}return noise+1/(1+a)+1/(1+b);};
 function fittedRisk(f,delta){const a=f.i<4?f.u:0,b=f.j<4?f.v:0,c=f.i>=4?f.u:0,e=f.j>=4?f.v:0;return noise+(1-a-b)**2+(1-c-e)**2+delta[f.i]*f.u**2+delta[f.j]*f.v**2;}
 function summarize(fs,delta,opt){const counts={},orbits={},inc=Array(d).fill(0);let risk=0,excess=0,emp=0,dist=0,balanced=0;for(const f of fs){counts[f.mask]=(counts[f.mask]||0)+1;const o=+(f.i<4)+ +(f.j<4);orbits[o]=(orbits[o]||0)+1;inc[f.i]++;inc[f.j]++;risk+=f.risk;excess+=f.excess;emp+=f.emp;dist+=+(f.mask===((1<<3)|(1<<7)));balanced+=+(o===1);}const denom=R*(R-1),collision=o=>Object.values(o).reduce((a,v)=>a+v*(v-1),0)/denom,overlap=collision(inc);return {exactAgreement:collision(counts),chanceCorrectedOverlap:(overlap-k*k/d)/(k-k*k/d),orbitAgreement:collision(orbits),balancedRate:balanced/R,meanFittedRisk:risk/R,meanSupportExcess:excess/R,meanEmpiricalExcess:emp/R,distinguishedRate:dist/R,counts,featureCounts:inc};}
 const rows=[];let fits=0,checks=0;
 for(const law of ["symmetric","weak","strong"]){const delta=Array(d).fill(.2);if(law!=="symmetric")delta[3]=delta[7]=law==="weak"?.16:.02;let opt=Infinity;for(let i=0;i<d;i++)for(let j=i+1;j<d;j++)opt=Math.min(opt,optRisk(i,j,delta));
 for(const n of ns){const all=Object.fromEntries(methods.map(m=>[m,{raw:[],shuffled:[]}]));
 for(let rep=0;rep<R;rep++){const {G,b}=sample(n,delta),raw=select(G,b,identity),shuf=select(G,b,perm());check(Math.abs(raw.best_subset.gain-shuf.best_subset.gain)<1e-9,"BSS invariance");check(raw.best_subset.mask===shuf.best_subset.mask,"BSS support invariance");check(raw.forward.mask===shuf.forward.mask,"forward invariance");checks+=3;
 for(const m of methods)for(const [arm,sel] of [["raw",raw],["shuffled",shuf]]){const f=sel[m],risk=fittedRisk(f,delta),excess=optRisk(f.i,f.j,delta)-opt,emp=raw.best_subset.gain-f.gain;check(excess>=-1e-12&&risk>=opt-1e-10&&emp>=-1e-10,"risk");if(m==="tolerance_first")check(emp<=.0200000001,"tolerance");all[m][arm].push({...f,risk,excess,emp});fits++;}}
 for(const m of methods){const a=all[m],raw=summarize(a.raw,delta,opt),shuffled=summarize(a.shuffled,delta,opt);rows.push({law,n,m,opt,raw,shuffled,agreementGap:raw.exactAgreement-shuffled.exactAgreement,pairedDisagreement:a.raw.reduce((s,f,i)=>s+ +(f.mask!==a.shuffled[i].mask),0)/R});}
 }}
 const gate=rows.some(r=>r.law==="symmetric"&&["best_subset","forward"].includes(r.m)&&r.agreementGap>=.1);
 return {seed:20261202,replicates:R,fitCount:fits,invarianceChecks:checks,gate,rows};
}
console.log(JSON.stringify(run(),null,2));

// Locked protocol: research/FALSIFICATION_PROTOCOL.md. Run with node experiments/falsification.mjs.
function run(){
 const D=4,N=16,alpha=.04,beta=.01,K=32,reps=100,ns=[512,4096,32768,131072],names=["B31","B38","B40","oracle_B31"];
 const pair=[];for(let i=0;i<D;i++)for(let j=i+1;j<D;j++)pair.push([i,j]);
 const x=Array.from({length:N},(_,s)=>Array.from({length:D},(_,j)=>(s&(1<<j))?1:-1));
 const dot=(a,b)=>a.reduce((s,z,i)=>s+z*b[i],0);
 const norm=(a,p)=>Math.sqrt(Math.max(0,a.reduce((s,z,i)=>s+z*z*p[i],0)));
 const proj=(f,p,j)=>f.map((z,i)=>{let k=i^(1<<j);return (p[i]*z+p[k]*f[k])/(p[i]+p[k]);});
 let seed=20261201;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
 const stats=()=>({total:0,decisive:0,correct:0,wrong:0,familyWrong:0,familyMiss:0,nearTotal:0,nearCorrect:0,truth:[0,0,0,0],correctBy:[0,0,0,0],normRadius:0,centerRadius:0,ms:0});
 const assert=(a,m)=>{if(!a)throw Error(m);};
 const laws=["independent","ising","rare","interaction"].map(name=>{
  const p=x.map(z=>name==="ising"?Math.exp(.3*z.reduce((a,b)=>a+b,0)+.5*z.slice(1).reduce((a,b,j)=>a+b*z[j],0)):name==="rare"?(z[0]===1?.01:.99)/8:1/16);
  const total=p.reduce((a,b)=>a+b);for(let i=0;i<N;i++)p[i]/=total;
  const m=x.map(z=>name==="interaction"?.45*z[0]+.25*z[1]+.25*z[2]*z[3]:dot(z,name==="rare"?[.5,.25,.15,.05]:[.55,.25,.12,.05]));
  const u=Array.from({length:D},(_,j)=>proj(m,p,j));
  const c=u.map(v=>dot(v.map(z=>z*z),p));
  const truth=pair.map(([i,j])=>{const C=c[j]-c[i],R=norm(u[j].map((z,k)=>z-u[i][k]),p),theta=R>1e-12?C*C/(R*R):0;
    const qs=[.005,.02,.08,.2].map(eps=>({eps,near:false}));if(theta>1e-12)for(const q of [.5,.9,1.1,2])qs.push({eps:q*theta,near:q===.9||q===1.1});
    for(const q of qs){const r=Math.sqrt(q.eps)*R;q.cls=C>r+1e-12?0:C< -r-1e-12?1:Math.abs(C)<r-1e-12?2:3;}
    return {C,R,theta,qs};
  });
  const joint=p.flatMap((z,i)=>[z*(1-m[i])/2,z*(1+m[i])/2]);let s=0;const cdf=joint.map(z=>s+=z);cdf[31]=1;
  return {name,p,m,u,truth,cdf};
 });
 function sample(n,cdf){const a=new Int32Array(32);for(let k=0;k<n;k++){const t=rnd();let l=0,h=31;while(l<h){const m=(l+h)>>>1;if(t<cdf[m])h=m;else l=m+1;}a[l]++;}return a;}
 function train(a){const count=Array.from({length:N},(_,k)=>a[2*k]+a[2*k+1]),sy=Array.from({length:N},(_,k)=>a[2*k+1]-a[2*k]);const u=[],e=[];
  for(let j=0;j<D;j++){const b=1<<j;let radius=0;u.push(count.map((z,k)=>{const l=k^b,n=z+count[l];radius=Math.max(radius,n?Math.min(2,Math.sqrt(2*Math.log(2*K/beta)/n)):1);return n?(sy[k]+sy[l])/n:0;}));e.push(radius);}return {u,e};}
 function evaluate(u,e,count,sy,n,name){
  const E=Math.max(...e),t0=Math.log((name==="B40"?8:4)*D*D/alpha),g=Math.sqrt(2*t0/n),a=Math.sqrt(8*t0/n)+E*E;
  const rank=(3*Math.sqrt(Math.log(4/alpha)+(D-1)*Math.log(1+2*Math.sqrt(n)))+2)/Math.sqrt(n);
  const globalNorm=name==="B40"?Math.min(Math.sqrt(g),rank):Math.sqrt(g);
  const t=Math.log(4*pair.length/alpha),out=[];
  for(const [i,j] of pair){
   let cs=0,z2=0;
   for(let k=0;k<N;k++){const du=u[j][k]-u[i][k];cs+=du*(2*sy[k]-(u[j][k]+u[i][k])*count[k]);z2+=du*du*count[k];}
   cs/=n;const z=Math.sqrt(z2/n);
   if(name==="B31"||name==="oracle_B31"){const nr=6*Math.sqrt(t/n),ct=4*(z+nr)*Math.sqrt(2*t/n)+16*t/(3*n);out.push({cl:cs-ct-e[i]**2,ch:cs+ct+e[j]**2,rl:Math.max(0,z-nr-e[i]-e[j]),rh:z+nr+e[i]+e[j],nr:nr+e[i]+e[j],cr:ct+(e[i]**2+e[j]**2)/2});}
   else{const nr=2*(E+globalNorm);out.push({cl:cs-2*a,ch:cs+2*a,rl:Math.max(0,z-nr),rh:z+nr,nr,cr:2*a});}
  }return out;
 }
 function record(s,boxes,truth,elapsed){let fw=false,miss=false;s.ms+=elapsed;
  for(let i=0;i<pair.length;i++){const b=boxes[i],t=truth[i];s.normRadius+=b.nr;s.centerRadius+=b.cr;
    if(t.C<b.cl-1e-12||t.C>b.ch+1e-12||t.R<b.rl-1e-12||t.R>b.rh+1e-12)miss=true;
    for(const q of t.qs){const p=Math.sqrt(q.eps);const cls=b.cl>p*b.rh?0:b.ch< -p*b.rh?1:Math.max(Math.abs(b.cl),Math.abs(b.ch))<p*b.rl?2:-1;
      s.total++;s.truth[q.cls]++;if(q.near)s.nearTotal++;if(cls>=0){s.decisive++;if(cls===q.cls){s.correct++;s.correctBy[q.cls]++;if(q.near)s.nearCorrect++;}else{s.wrong++;fw=true;}}
    }
  }s.familyWrong+=+fw;s.familyMiss+=+miss;
 }
 const results=[];
 for(const law of laws)for(const n of ns){
  const st=Object.fromEntries(names.map(name=>[name,stats()]));let nuisance=0,nuisanceMiss=0;
  for(let rep=0;rep<reps;rep++){const tr=train(sample(n,law.cdf)),ev=sample(n,law.cdf),count=Array.from({length:N},(_,k)=>ev[2*k]+ev[2*k+1]),sy=Array.from({length:N},(_,k)=>ev[2*k+1]-ev[2*k]);nuisance+=Math.max(...tr.e);
   nuisanceMiss+=+(tr.u.some((u,i)=>norm(u.map((z,k)=>z-law.u[i][k]),law.p)>tr.e[i]+1e-12));
   for(const name of names){const start=Date.now(),oracle=name==="oracle_B31";const boxes=evaluate(oracle?law.u:tr.u,oracle?[0,0,0,0]:tr.e,count,sy,n,name);record(st[name],boxes,law.truth,Date.now()-start);}
  }
  for(const name of names){const s=st[name];assert(s.correct+s.wrong===s.decisive&&s.truth.reduce((a,b)=>a+b)===s.total,"counts");s.yield=s.correct/s.total;s.abstain=1-s.decisive/s.total;s.nearYield=s.nearCorrect/s.nearTotal;s.meanNormRadius=s.normRadius/(reps*pair.length);s.meanCenterRadius=s.centerRadius/(reps*pair.length);s.meanEvaluationMs=s.ms/reps;delete s.normRadius;delete s.centerRadius;delete s.ms;}
  results.push({law:law.name,n,reps,meanMaxNuisance:nuisance/reps,nuisanceMiss,methods:st});
 }
 const gates=ns.filter(n=>n<=32768).map(n=>{const rows=results.filter(r=>r.n===n);return {n,yieldLaws:rows.filter(r=>r.methods.B40.yield>=.2).length,gainLaws:rows.filter(r=>r.methods.B40.yield-r.methods.B38.yield>=.05).length};});
 const pass=gates.some(g=>g.yieldLaws>=3&&g.gainLaws>=2)&&results.every(r=>r.methods.B40.familyWrong/reps<=.05);
 return {seed:20261201,results,gates,pass,truth:laws.map(l=>({law:l.name,pairs:l.truth.map(t=>({C:t.C,R:t.R,theta:t.theta}))}))};
}
console.log(JSON.stringify(run(),null,2));

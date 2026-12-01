// Finite-population conditional difference-PFI oracle; deterministic regression checks.
function run(){
 const ok=(x,m)=>{if(!x)throw Error(m)};
 const near=(a,b)=>Math.abs(a-b)<=1e-8*Math.max(1,Math.abs(a),Math.abs(b));
 let seed=20261205;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed+.5)/4294967296};
 let pairChecks=0,donorChecks=0,completionChecks=0,nestingChecks=0,emptyChecks=0;
 function oracle(X,p,m){
  const n=X.length,d=X[0].length;
  const ip=(a,b)=>a.reduce((s,x,i)=>s+p[i]*x*b[i],0),norm=a=>Math.sqrt(Math.max(0,ip(a,a)));
  const sub=(a,b)=>a.map((x,i)=>x-b[i]),scale=(a,s)=>a.map(x=>x*s);
  const groups=Array.from({length:d},(_,j)=>X.map(x=>JSON.stringify(x.filter((_,k)=>k!==j))));
  const conditional=(f,j)=>{const a=new Map();for(let i=0;i<n;i++){const k=groups[j][i],v=a.get(k)||[0,0];v[0]+=p[i]*f[i];v[1]+=p[i];a.set(k,v);}return groups[j].map(k=>{const v=a.get(k);return v[0]/v[1]})};
  const u=groups.map((_,j)=>conditional(m,j));
  const direct=(f,j)=>{let v=0;for(let i=0;i<n;i++){let mass=0;for(let k=0;k<n;k++)if(groups[j][i]===groups[j][k])mass+=p[k];for(let k=0;k<n;k++)if(groups[j][i]===groups[j][k])v+=p[i]*p[k]/mass*((m[i]-f[k])**2-(m[i]-f[i])**2);}return v};
  function space(dict){
   const Q=[];
   for(const f of dict){let a=f.slice();for(let pass=0;pass<2;pass++)for(const q of Q)a=sub(a,scale(q,ip(q,a)));const r=norm(a);if(r>1e-10*Math.max(1,norm(f)))Q.push(scale(a,1/r));}
   const project=f=>{const a=Array(n).fill(0);for(const q of Q){const v=ip(q,f);for(let i=0;i<n;i++)a[i]+=v*q[i]}return a};
   const center=project(m),gap=norm(sub(center,m))**2;
   function interval(v,eps,relative=false){const slack=relative?eps:eps-gap;if(slack < -1e-9)return null;
    const w=project(v),r=norm(w),mid=ip(v,center),h=Math.sqrt(Math.max(0,slack));
    const lo=r>1e-12?sub(center,scale(w,h/r)):center.slice(),hi=r>1e-12?sub(center,scale(w,-h/r)):center.slice();
    return {lo:mid-h*r,hi:mid+h*r,loWitness:lo,hiWitness:hi,gap,rank:Q.length};
   }
   return {interval,project,gap,rank:Q.length};
  }
  return {space,conditional,direct,ip,norm,u,contrast:(j,k)=>scale(sub(u[k],u[j]),2),risk:f=>norm(sub(f,m))**2};
 }
 const fullDict=n=>Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>+(i===j)));
 const binary=d=>Array.from({length:2**d},(_,i)=>Array.from({length:d},(_,j)=>(i&(1<<j))?1:-1));
 for(let d=2;d<=5;d++)for(let t=0;t<20;t++){
  const X=binary(d),n=X.length,p=X.map(()=>.1+rnd()),s=p.reduce((a,b)=>a+b);for(let i=0;i<n;i++)p[i]/=s;
  const m=X.map(()=>2*rnd()-1),O=oracle(X,p,m);
  const dict=[X.map(()=>1),...Array.from({length:d},(_,j)=>X.map(x=>x[j]))];
  const small=O.space(dict),big=O.space([...dict,X.map(x=>x[0]*x[1])]),full=O.space(fullDict(n));
  const eps=small.gap+.17;
  if(small.gap>1e-7){ok(small.interval(O.contrast(0,1),small.gap/2)===null,"empty");emptyChecks++;}
  for(let j=0;j<d;j++)for(let k=j+1;k<d;k++){
   const v=O.contrast(j,k),A=small.interval(v,eps),B=big.interval(v,eps),F=full.interval(v,eps);
   for(const z of [A,B,F])for(const [w,target] of [[z.loWitness,z.lo],[z.hiWitness,z.hi]]){
    ok(O.risk(w)<=eps+1e-8&&near(O.ip(v,w),target),"feasible extremum");
    ok(near(O.direct(w,j)-O.direct(w,k),target),"independent conditional donor enumeration");donorChecks++;
   }
   ok(A.lo>=B.lo-1e-8&&A.hi<=B.hi+1e-8&&B.lo>=F.lo-1e-8&&B.hi<=F.hi+1e-8,"nested common budget");nestingChecks++;
   const Q=small.interval(v,.17,true);ok(near(Q.lo,A.lo)&&near(Q.hi,A.hi),"budget conversion");pairChecks++;
  }
  const coefficients=Array.from({length:d+1},()=>rnd()-.5),ma=X.map(x=>coefficients[0]+x.reduce((s,z,j)=>s+z*coefficients[j+1],0));
  const U=oracle(X,p,ma),aug=U.space([...dict,...Array.from({length:d},(_,j)=>U.conditional(X.map(x=>x[j]),j))]),F=U.space(fullDict(n));
  for(let j=0;j<d;j++)for(let k=j+1;k<d;k++){const v=U.contrast(j,k),A=aug.interval(v,.2),B=F.interval(v,.2);ok(near(A.lo,B.lo)&&near(A.hi,B.hi),"B19 completion");completionChecks++;}
 }
 const cases=[];
 for(const d of [3,4,5,6])for(const rho of [.2,.6,.9]){
  const X=binary(d),p=X.map(x=>(1+rho*x.reduce((a,b)=>a*b))/X.length),m=X.map(x=>x[0]),O=oracle(X,p,m),eps=1-rho*rho/2;
  const D=[X.map(()=>1),...Array.from({length:d},(_,j)=>X.map(x=>x[j]))],V=O.space(D),W=O.space([...D,...Array.from({length:d},(_,j)=>O.conditional(X.map(x=>x[j]),j))]),F=O.space(fullDict(X.length)),v=O.contrast(0,1);
  const a=V.interval(v,eps),b=W.interval(v,eps),c=F.interval(v,eps);
  ok(a.lo>0&&b.lo<0&&near(b.lo,c.lo)&&near(b.hi,c.hi),"parity false consensus");
  ok(near(a.lo,2*(1-rho*rho)*(1-Math.sqrt(eps)))&&near(c.lo,2*(1-rho*rho)-2*Math.sqrt(eps*(1-rho*rho))),"analytic parity");
  cases.push({d,rho,epsilon:eps,additiveRank:V.rank,completedRank:W.rank,fullRank:F.rank,additiveMinimum:a.lo,completedMinimum:b.lo,fullMinimum:c.lo});
 }
 return {seed:20261205,pairChecks,donorChecks,completionChecks,nestingChecks,emptyChecks,cases};
}
console.log(JSON.stringify(run(),null,2));

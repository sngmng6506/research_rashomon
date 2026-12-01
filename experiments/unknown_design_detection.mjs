// Exact finite-cube mixture and conditional PFI arithmetic checks.
function run(){
 const ok=(b,m)=>{if(!b)throw Error(m)};
 const near=(a,b)=>Math.abs(a-b)<1e-9*Math.max(1,Math.abs(a),Math.abs(b));
 let likelihood=0,exhaustive=0,geometry=0;
 const rows=[];
 for(const d of [3,4,5,6,7]){
  const K=2**d,X=Array.from({length:K},(_,i)=>Array.from({length:d},(_,j)=>i&(1<<j)?1:-1));
  const sets=Array.from({length:2**(d-1)},(_,i)=>i).filter(i=>{let b=i,k=0;while(b){b&=b-1;k++}return k>=2});
  const chars=sets.map(s=>X.map(x=>x[0]*x.slice(1).reduce((v,z,i)=>s&(1<<i)?v*z:v,1)));
  for(const rho of [.1,.3,.5]){
   for(let i=0;i<sets.length;i++)for(let j=0;j<sets.length;j++){
    const m=chars[i].reduce((s,v,k)=>s+(1+rho*v)*(1+rho*chars[j][k])/K,0);
    ok(near(m,1+(i===j?rho*rho:0)),"likelihood product");likelihood++;
   }
   const eps=1-rho*rho/2;
   for(let i=0;i<sets.length;i++){
    const p=chars[i].map(x=>(1+rho*x)/K),m=X.map(x=>x[0]);
    const cond=(j)=>X.map((x,l)=>{let s=0,z=0;for(let k=0;k<K;k++)if(x.every((v,a)=>a===j||v===X[k][a])){s+=p[k]*m[k];z+=p[k]}return s/z});
    const a=cond(0),b=cond(1),v=b.map((z,j)=>2*(z-a[j]));
    const C=p.reduce((s,z,j)=>s+z*v[j]*m[j],0),R=Math.sqrt(p.reduce((s,z,j)=>s+z*v[j]**2,0));
    const proj=Array.from({length:d+1},(_,k)=>p.reduce((s,z,j)=>s+z*v[j]*(k===0?1:X[j][k-1]),0));
    const A=Math.hypot(...proj);
    ok(near(C,2*(1-rho*rho))&&near(R,2*Math.sqrt(1-rho*rho))&&near(A,2*(1-rho*rho)),"geometry");
    ok(C-Math.sqrt(eps)*A>0&&C-Math.sqrt(eps)*R<0,"opposite status");geometry++;
   }
   if(d<=4)for(const n of [1,2,3]){
     let sq=0,mean=0;
     for(let k=0;k<K**n;k++){let a=k,ids=[];for(let j=0;j<n;j++){ids.push(a%K);a=Math.floor(a/K)}
       const L=chars.reduce((s,c)=>s+ids.reduce((v,i)=>v*(1+rho*c[i]),1),0)/sets.length;
       mean+=L/K**n;sq+=(L-1)**2/K**n;exhaustive++;
     }
     ok(near(mean,1)&&near(sq,Math.expm1(n*Math.log1p(rho*rho))/sets.length),"mixture divergence");
   }
  }
 }
 for(const d of [4,8,16,32,64])for(const rho of [.1,.3,.5]){
   const M=2**(d-1)-d,alpha=.05;
   // TV <= .5 sqrt(chi2), sum errors <=2alpha requires TV>=1-2alpha.
   const lower=Math.ceil(Math.log1p(4*M*(1-2*alpha)**2)/Math.log1p(rho*rho));
   const upper=Math.ceil(8*Math.log(M/alpha)/(rho*rho));
   rows.push({d,rho,M,lower,upper,epsilon:1-rho*rho/2,knownDirectionUpper:Math.ceil(8*Math.log(1/alpha)/(rho*rho))});
 }
 return {likelihood,exhaustive,geometry,rows};
}
console.log(JSON.stringify(run(),null,2));

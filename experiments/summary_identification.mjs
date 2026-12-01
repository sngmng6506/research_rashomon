// Deterministic population moment and independent conditional donor checks.
function run(){
 const ok=(b,m)=>{if(!b)throw Error(m)};
 const near=(a,b)=>Math.abs(a-b)<=1e-8*Math.max(1,Math.abs(a),Math.abs(b));
 let geometry=0, donor=0, regression=0;
 const rows=[];
 for(const a of [.5,1,2])for(const ratio of [.2,.5,.9])for(const mult of [1,1.25,2,5,20]){
  const b=a*ratio,V=a*a*mult,C=a*a-b*b;
  const r0=a*b/V,rad=Math.sqrt(Math.max(0,(1-a*a/V)*(1-b*b/V)));
  const lo=r0-rad,hi=r0+rad;
  const qmax=a*a+b*b-2*a*b*lo,qmin=C*C/qmax;
  ok(near(qmin,a*a+b*b-2*a*b*hi)&&qmin>0&&qmax<=V+1e-9,"interval");
  for(const t of [0,.1,.5,.9,1]){
   const r=lo+(hi-lo)*t,b1=(a-r*b)/(1-r*r),b2=(b-r*a)/(1-r*r);
   const W=b1*a+b2*b;ok(W<=V+1e-8,"feasible");
   const g=Math.sqrt(Math.max(0,V-W));
   const X=[],p=[],m=[],u=[],v=[];
   for(const x of [-1,1])for(const y of [-1,1])for(const s of [-1,1])for(const z of [-1,1]){
     X.push([x,y,s,z]);p.push((1+r*x*y)/16);m.push(b1*x+b2*y+g*s*z);u.push(a*x);v.push(b*y);
   }
   const E=f=>f.reduce((s,z,i)=>s+p[i]*z,0);
   ok(near(E(m.map(z=>z*z)),V)&&near(E(u.map((z,i)=>z*v[i])),a*b*r),"moments");
   const cond=(f,ix)=>X.map(x=>{let n=0,d=0;for(let k=0;k<X.length;k++)if(ix.every(j=>x[j]===X[k][j])){n+=p[k]*f[k];d+=p[k]}return n/d});
   const U=cond(m,[0,2]),T=cond(m,[1,3]);
   ok(U.every((z,i)=>near(z,u[i]))&&T.every((z,i)=>near(z,v[i])),"conditional mean");regression++;
   const Q=E(U.map((z,i)=>(z-T[i])**2)),theta=C*C/Q;
   ok(Q>=qmin-1e-8&&Q<=qmax+1e-8&&theta>=qmin-1e-8&&theta<=qmax+1e-8,"identified interval");
   if(t===0)ok(near(theta,qmin),"lower endpoint");
   if(t===1)ok(near(theta,qmax),"upper endpoint");
   for(const eps of [qmin/2,(qmin+qmax)/2,2*qmax]){
     const f=m.map((z,i)=>z-Math.sqrt(eps/Q)*(U[i]-T[i]));
     const risk=E(f.map((z,i)=>(z-m[i])**2));
     function pfi(j){let s=0;const ix=j===0?[1,3]:[0,2];for(let i=0;i<X.length;i++){let mass=0;for(let k=0;k<X.length;k++)if(ix.every(j=>X[i][j]===X[k][j]))mass+=p[k];for(let k=0;k<X.length;k++)if(ix.every(j=>X[i][j]===X[k][j]))s+=p[i]*p[k]/mass*((m[i]-f[k])**2-(m[i]-f[i])**2)}return s}
     ok(near(risk,eps)&&near(pfi(0)-pfi(1),2*(C-Math.sqrt(eps*Q))),"direct donor");donor++;
   }
   geometry++;
  }
  if(a===1&&ratio===.5)rows.push({a,b,V,qmin,qmax,thresholdMin:qmin,thresholdMax:qmax});
 }
 return {geometry,regression,donor,rows};
}
console.log(JSON.stringify(run(),null,2));

// Deterministic weighted finite-support checks of full-reference margins and one-sided score biases.
function run(){
 const chk=(b,msg)=>{if(!b)throw Error(msg)};
 const close=(a,b)=>Math.abs(a-b)<1e-9*Math.max(1,Math.abs(a),Math.abs(b));
 const N=8,x=Array.from({length:N},(_,i)=>i),dot=(p,a,b)=>a.reduce((s,z,i)=>s+p[i]*z*b[i],0);
 const sub=(a,b)=>a.map((z,i)=>z-b[i]),add=(a,b)=>a.map((z,i)=>z+b[i]),scale=(a,k)=>a.map(z=>z*k);
 const norm=(p,a)=>Math.sqrt(dot(p,a,a));
 let seed=12345;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2**32;};
 let geometry=0,scores=0,certificates=0,sharp=0;
 for(let t=0;t<100;t++){
   let p=x.map(()=>.2+rnd());const z=p.reduce((a,b)=>a+b);p=scale(p,1/z);
   const m=x.map(()=>2*rnd()-1),T=(j,f)=>x.map(i=>{const k=i^(1<<j);return (p[i]*f[i]+p[k]*f[k])/(p[i]+p[k]);});
   const eps=.03+.4*rnd();
   for(let j=0;j<3;j++)for(let k=j+1;k<3;k++){
     const u=T(k,m),v=T(j,m),d=sub(u,v),q=dot(p,d,d),C=dot(p,u,u)-dot(p,v,v);
     chk(close(dot(p,m,d),C),"center");
     const f=sub(m,scale(d,Math.sqrt(eps/q)));
     chk(close(dot(p,sub(f,m),sub(f,m)),eps),"risk attainment");
     const sw=(l)=>x.reduce((s,i)=>{const z=i^(1<<l);return s+p[i]*(p[i]*(m[i]-f[i])**2+p[z]*(m[i]-f[z])**2)/(p[i]+p[z]);},0);
     chk(close(sw(j)-sw(k),2*(C-Math.sqrt(eps*q))),"full margin");
     geometry++;
     // arbitrary bounded nuisance approximations, measurable w.r.t. indicated subsets.
     const uh=T(k,x.map(()=>2*rnd()-1)),vh=T(j,x.map(()=>2*rnd()-1)),dh=sub(uh,vh);
     const a=T(k,d),b=T(j,d),ah=T(k,x.map(()=>4*rnd()-2)),bh=T(j,x.map(()=>4*rnd()-2));
     const du=sub(uh,u),dv=sub(vh,v);
     const scoreC=x.map(i=>2*m[i]*(uh[i]-vh[i])-uh[i]**2+vh[i]**2);
     const scoreQ=x.map(i=>dh[i]**2+2*ah[i]*(m[i]-uh[i])-2*bh[i]*(m[i]-vh[i]));
     const ec=dot(p,scoreC,x.map(()=>1)),eq=dot(p,scoreQ,x.map(()=>1));
     chk(close(ec-C,-dot(p,du,du)+dot(p,dv,dv)),"center bias");
     chk(close(eq-q,dot(p,sub(du,dv),sub(du,dv))-2*dot(p,sub(ah,a),du)+2*dot(p,sub(bh,b),dv)),"norm bias");
     scores++;
     const eu=norm(p,du),ev=norm(p,dv),ea=norm(p,sub(ah,a)),eb=norm(p,sub(bh,b));
     const loC=ec-ev**2,hiQ=Math.max(0,eq+2*ea*eu+2*eb*ev);
     chk(loC<=C+1e-9&&hiQ>=q-1e-9&&2*(loC-Math.sqrt(eps*hiQ))<=2*(C-Math.sqrt(eps*q))+1e-9,"one-sided certificate");
     certificates++;
   }
 }
 // Exact sharp misspecification family under independent Rademachers.
 for(const tau of [0,.01,.05,.1,.25,.5])for(const eps of [.01,.1,.5,1]){
   const p=x.map(()=>1/8),sign=(i,j)=>(i&(1<<j))?-1:1;
   const T=(j,f)=>x.map(i=>(f[i]+f[i^(1<<j)])/2);
   const base=x.map(i=>sign(i,0)),r=x.map(i=>tau*sign(i,1)*sign(i,2)),m=add(base,r),d=sub(T(1,m),T(0,m));
   const full=2*(dot(p,m,d)-Math.sqrt(eps)*norm(p,d));
   const restricted=2*(1-Math.sqrt(eps));
   chk(close(restricted-full,2*tau*tau+2*Math.sqrt(eps)*(Math.sqrt(1+tau*tau)-1)),"sharp invariant misspecification");
   sharp++;
 }
 return {geometry,scores,certificates,sharp};
}
console.log('PASS',run());

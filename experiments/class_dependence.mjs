// Deterministic finite-support conditional-PFI and projection identities; not a performance benchmark.
function run(){
 const assert=(x,m)=>{if(!x)throw Error(m)};
 const close=(a,b)=>Math.abs(a-b)<1e-10;
 let checks=0, projections=0, reversals=0;
 for(const rho of [0,.25,.5,.75])for(const b of [.5,1,1.5]){
   const xs=[];for(const y of [-1,0,1])for(const x of [-1,1]){
     const H=2*y*y-1,w=(y===0?.5:.25)*(1+x*rho*H)/2;
     xs.push({x,y,H,w,m:x+b*y});
   }
   const E=f=>xs.reduce((s,z)=>s+z.w*f(z),0);
   const v=z=>2*(z.x-rho*z.H-b*z.y);
   const proj=z=>2*((1-rho*rho)*z.x-b*z.y);
   const norm=f=>E(z=>f(z)**2);
   assert(close(norm(proj),4*((1-rho*rho)**2+b*b/2)),"projection norm");
   assert(close(norm(v),4*(1-rho*rho+b*b/2)),"full norm");
   assert(close(norm(z=>v(z)-proj(z)),4*rho*rho*(1-rho*rho)),"added norm");
   for(const key of ["x","y"])assert(close(E(z=>(v(z)-proj(z))*z[key]),0),"orthogonal residual");
   assert(close(E(z=>v(z)*z.m),2*(1-rho*rho)-b*b),"center");
   projections++;
   for(const a of [-1,0,1,2])for(const c of [-1,.5,2])for(const k of [-1,0,1]){
     const f=z=>a*z.x+c*z.y+k*z.H;
     const risk=E(z=>(z.m-f(z))**2);
     let switched=[0,0];
     for(const z of xs)for(const zp of xs){
       for(let j=0;j<2;j++){
         if(j===0&&z.y!==zp.y||j===1&&z.x!==zp.x)continue;
         const den=E(u=>(j===0?u.y===z.y:u.x===z.x)?1:0);
         switched[j]+=z.w*zp.w/den*(z.m-f(zp))**2;
       }
     }
     const I=switched.map(s=>s-risk);
     assert(close(I[0]-I[1],E(z=>v(z)*f(z))),"conditional PFI identity");
     checks++;
   }
   if(rho>0 && 2*(1-rho*rho)-b*b>0){
     const center=E(z=>v(z)*z.m),a2=norm(proj),v2=norm(v);
     const eps=(center*center/a2+center*center/v2)/2;
     const f1=z=>z.m-Math.sqrt(eps/a2)*proj(z);
     const f2=z=>z.m-Math.sqrt(eps/v2)*v(z);
     assert(close(E(z=>(f1(z)-z.m)**2),eps)&&close(E(z=>(f2(z)-z.m)**2),eps),"attainable risks");
     assert(E(z=>v(z)*f1(z))>0&&E(z=>v(z)*f2(z))<0,"consensus loss");
     reversals++;
   }
 }
 return {checks,projections,reversals};
}
console.log('PASS',run());

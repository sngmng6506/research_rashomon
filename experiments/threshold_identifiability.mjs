// Deterministic algebra and confidence-event implication checks, not empirical coverage.
function run(){
 const ok=(b,m)=>{if(!b)throw Error(m)};
 const close=(a,b)=>Math.abs(a-b)<=1e-10*Math.max(1,Math.abs(a),Math.abs(b));
 let gaussian=0,weak=0,confidence=0;
 for(const a of [1,2,3])for(const b of [.25,.5,.75]){
   const rho=2*a*b/(a*a+b*b),R=a*a+b*b,C=a*a-b*b;
   for(const r of [0,rho]){
     const beta1=(a-r*b)/(1-r*r),beta2=(b-r*a)/(1-r*r);
     ok(close(beta1+r*beta2,a)&&close(beta2+r*beta1,b),"reduced regressions");
     ok(close(beta1*a+beta2*b,R),"same full risk");
     const Q=R-2*a*b*r,theta=C*C/Q;
     ok(close(theta,r===0?C*C/R:R),"threshold");gaussian++;
   }
 }
 for(const n of [1,2,4,16,100,1000,1000000]){
   const s=1/(8*Math.sqrt(n)),rho=Math.sqrt(1-s*s),a=Math.sqrt((1+s)/2),b=Math.sqrt((1-s)/2);
   const z1=a-rho*b,z2=-s*b;
   ok(close(rho*a-s*b,b)&&close(z1,s*a)&&close(z2,-s*b),"eigenfunction");
   for(const t of [0,s]){
     const C=s+t*t,Q=s*s+t*t,theta=C*C/Q;
     ok(t===0?close(theta,1):theta<=81/128+1e-12,"threshold gap");
     const margin=2*(C-Math.sqrt(.75*Q));
     ok(t===0?margin>0:margin<0,"consensus");
     weak++;
   }
   ok(close(n*s*s/2,1/128),"KL");
 }
 // Verify deterministic implication of a Bernstein event to a norm error bound,
 // and the one-sided radius certificate on a grid of possible events.
 for(const n of [2,10,100,1000,10000])for(const t of [.1,1,3,10])for(const z of [0,.01,.1,.5,1,2]){
   const L=4,rad=Math.sqrt(2*L*z*z*t/n)+2*L*t/(3*n);
   for(const qhat of [Math.max(0,z*z-rad),z*z,Math.min(L,z*z+rad)]){
     ok(Math.abs(Math.sqrt(qhat)-z)<=3*Math.sqrt(L*t/n)+1e-10,"norm confidence");
     for(const e of [0,.05,.2]){
       const zhi=Math.sqrt(qhat)+6*Math.sqrt(t/n);
       ok(zhi+e>=z+e-1e-10,"norm upper");confidence++;
     }
   }
 }
 return {gaussian,weak,confidence};
}
console.log('PASS',run());

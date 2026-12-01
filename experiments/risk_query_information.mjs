// Deterministic algebra checks; run with node. Not an ML benchmark.
function run(){
 const assert=(x,m)=>{if(!x)throw Error(m)};
 const close=(a,b)=>Math.abs(a-b)<1e-8*Math.max(1,Math.abs(a),Math.abs(b));
 let count=0, checks=0;
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
 for(const v of [0.5,1,2])for(const r of [-0.4,0,0.4])for(const b of [[1,2],[-1,0],[0.2,-0.7]])for(const beta of [[1,1],[-0.5,2],[0,1]]){
   const S=[[v,r],[r,1.5]], c=20;
   const L=x=>c-2*dot(b,x)+dot(x,S.map(row=>dot(row,x)));
   for(let j=0;j<2;j++){
     const I=2*beta[j]*(b[j]-S[j][1-j]*beta[1-j]);
     const ab=beta.map((x,k)=>k===j?0:x);
     assert(close(I,L(ab)-L(beta)+beta[j]**2*S[j][j]),"ablation");
     for(const h of [0.125,0.25,0.5]){
       const lp=L(beta.map((x,k)=>x+(k===j?h:0)));
       const lm=L(beta.map((x,k)=>x-(k===j?h:0)));
       assert(close(I,beta[j]**2*(lp+lm-2*L(beta))/h**2-beta[j]*(lp-lm)/(2*h)),"finite difference");
       checks++;
     }
   } count++;
 }
 let oracle=0;
 for(const eps of [1,0.1,0.01,0.001])for(const ratio of [0,0.001,0.01,0.1,1,10]){
   const eta=ratio*eps,h=Math.sqrt(eps/2),delta=Math.min(1,2*eta/(h*h)),v0=1,v1=1+delta;
   const risk=(v,x)=>1+v*(x-1)**2;
   for(let k=0;k<=100;k++){
     const x=1-h+2*h*k/100, mid=(risk(v0,x)+risk(v1,x))/2;
     assert(risk(v1,x)-1<=eps+1e-12,"common feasible");
     assert(Math.abs(mid-risk(v0,x))<=eta+1e-12 && Math.abs(mid-risk(v1,x))<=eta+1e-12,"common oracle");
   }
   const norm=v=>4*Math.sqrt(v);
   assert((norm(v1)-norm(v0))/2>=delta/Math.sqrt(2)-1e-12,"lower bound");
   for(const v of [1,1.25,1.5,1.75,2])for(const error of [-eta,eta]){
     const vh=Math.max(1,Math.min(2,(risk(v,1+h)+error-1)/(h*h)));
     assert(Math.abs(norm(vh)-norm(v))<=2*Math.min(1,eta/(h*h))+1e-9,"upper bound");
   }oracle++;
 }
 return {count,checks,oracle};
}
console.log('PASS',run());

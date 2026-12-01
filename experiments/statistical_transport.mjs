// Deterministic exact dyadic moment checks and numerical chi-square identities; no empirical benchmark.
function run(){
 const N=256, xs=[];for(const x of [-1,0,1])for(const y of [-1,0,1])xs.push([x,y]);
 const assert=(x,m)=>{if(!x)throw Error(m)};
 function stats(q){
   let m=0,z=0,a=0,b=0,c=0;for(let i=0;i<9;i++){const [x,y]=xs[i],w=q[i];m+=w*x;z+=w*y;a+=w*x*x;b+=w*y*y;c+=w*x*y;}
   const v=N*a-m*m,w=N*b-z*z,cov=N*c-m*z;
   return {m,z,a,b,g:8*v-2*w,gB:16*v-2*w+4*cov};
 }
 let witnesses=0,checks=0;
 for(let t=-32;t<=32;t+=2){
   const p=xs.map(([x,y])=>(x===0?128:64+x*t/2)*(y===0?2:1)/4);
   const base=stats(p);
   assert(p.reduce((a,b)=>a+b,0)===N&&base.m===t&&base.z===0,"source");
   assert(base.a===N/2&&base.b===N/2&&base.g===3*N*N-8*t*t,"source risks");
   for(let d=0;d<=16;d++){
     const q=p.slice(),sg=t<0?-1:1;
     q[sg>0?1:7]-=d;q[sg>0?7:1]+=d;
     const s=stats(q);
     assert(q.every(x=>x>=0)&&s.a===base.a&&s.b===base.b,"feasible");
     assert(s.gB>s.g&&base.gB>base.g,"active");
     assert(base.g-s.g===32*Math.abs(t)*d+32*d*d,"sharp formula");
     witnesses++;
   }
   // Exhaust every single-atom transfer within a fixed loss-vector cell.
   for(let i=0;i<9;i++)for(let j=0;j<9;j++)if(i!==j&&xs[i].every((v,k)=>v*v===xs[j][k]*xs[j][k])){
     for(let d=1;d<=16;d++){const q=p.slice();q[i]-=d;q[j]+=d;if(q[i]<0)continue;const s=stats(q);
       assert(s.a===base.a&&s.b===base.b&&s.gB>s.g,"risk/active");
       assert(Math.abs(base.g-s.g)<=32*Math.abs(t)*d+32*d*d,"modulus upper");checks++;
     }
   }
 }
 let mixtures=0;
 for(let n=1;n<=8;n++)for(const t of [1/32,1/16,1/8]){
   // exact finite law enumeration, floating arithmetic check
   let chi=0;
   function rec(j,p,lr){if(j===n){chi+=p*(lr-1)**2;return;}for(const [mass,r] of [[.25,1-2*t],[.5,1],[.25,1+2*t]])rec(j+1,p*mass,lr*r);}
   rec(0,1,1);
   assert(Math.abs(chi-((1+2*t*t)**n-1))<1e-10,"chi square");mixtures++;
 }
 return {witnesses,checks,mixtures};
}
console.log('PASS',run());

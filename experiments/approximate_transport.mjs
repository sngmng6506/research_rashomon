// Integer arithmetic for A1 and approximate risk bounds; not an ML benchmark.
function run(){
 const N=256, xs=[];for(const a of [-1,0,1])for(const b of [-1,0,1])xs.push([a,b]);
 const p=xs.map(([a,b])=>16*(a===0?2:1)*(b===0?2:1));
 const assert=(v,m)=>{if(!v)throw Error(m)};
 function stats(q){
   let m1=0,m2=0,s1=0,s2=0,c=0;
   for(let i=0;i<9;i++){let [x,y]=xs[i],w=q[i];m1+=w*x;m2+=w*y;s1+=w*x*x;s2+=w*y*y;c+=w*x*y;}
   let v1=N*s1-m1*m1,v2=N*s2-m2*m2,cov=N*c-m1*m2;
   const gA=8*v1-2*v2,gB=16*v1-2*v2+4*cov;
   const k=q.reduce((s,x,i)=>s+Math.abs(x-p[i]),0)/2,r=Math.max(Math.abs(s1-N/2),4*Math.abs(s2-N/2));
   assert(q.every(x=>x>=0)&&q.reduce((s,x)=>s+x,0)===N,"probability");
   assert(k<=32,"TV");
   assert(s1/N<=.75&&4*s2/N>.75,"membership");
   assert(gB>gA,"active model");
   const change=gA-3*N*N;
   assert(Math.abs(change)<=10*Math.min(r,k)*N+32*k*k,"uniform upper");
   return {k,r,change};
 }
 let witnessCases=0;
 for(let k=1;k<=32;k++)for(const r of new Set([0,1,Math.floor(k/2),k,2*k,64])){
   let q=p.slice();q[1]-=k;q[7]+=k;const a=stats(q);
   assert(a.r===0&&a.change===-32*k*k,"quadratic witness");
   const s=Math.min(r,k);q=p.slice();q[1]-=s;q[4]+=s;const b=stats(q);
   assert(b.r===s&&b.change===-8*s*N-8*s*s,"linear witness");
   const lower=Math.max(-a.change,-b.change);
   assert(lower>=4*s*N+16*k*k,"matched lower");
   witnessCases++;
 }
 let state=20261201;function rand(n){state=(Math.imul(state,1664525)+1013904223)>>>0;return state%n;}
 let arbitrary=0;
 for(let i=0;i<2000;i++){
   const q=p.slice(),k=1+rand(32);
   for(let j=0;j<k;j++){const a=rand(9),b=rand(9);if(q[a]>0){q[a]--;q[b]++;}}
   stats(q);arbitrary++;
 }
 // Two active abstract quadratic margins: min(0,t^2) is identically zero,
 // but min(0,-t^2) has quadratic worst-case degradation.
 for(let i=-32;i<=32;i++){
   assert(Math.min(0,i*i)===0,"tie flat");
   assert(Math.min(0,-i*i)===-i*i,"tie negative");
 }
 return {witnessCases,arbitrary,tieCases:65};
}
console.log('PASS',run());

// Canonical-block and spectral-bin numerical checks; no empirical ML benchmark.
function run(){
 const assert=(x,m)=>{if(!x)throw Error(m)};
 const close=(a,b)=>Math.abs(a-b)<=1e-10*Math.max(1,Math.abs(a),Math.abs(b));
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=a=>Math.sqrt(dot(a,a)),scale=(a,k)=>a.map(x=>x*k),sub=(a,b)=>a.map((x,i)=>x-b[i]);
 let blocks=0,rankOnly=0,tails=0,spectral=0;
 for(const rho of [.2,.5,.8,.95])for(let n=1;n<=20;n++){
   const r=rho**n,s=Math.sqrt(1-r*r), e=[1,0],z=[r,s];
   const P=x=>[x[0],0], Q=x=>scale(z,dot(z,x)),D=x=>sub(P(x),Q(x));
   for(const x of [[1,0],[0,1],[.3,-.7]])assert(norm(sub(D(D(x)),scale(x,s*s)))<1e-10,"D squared");
   const w=sub(e,scale(z,r/(1+s)));
   assert(norm(sub(D(w),scale(w,s)))<1e-10,"ranking eigenspace");
   const residue=sub(P(w),scale(w,dot(P(w),w)/dot(w,w)));
   assert(norm(residue)>0,"not individual-invariant");
   blocks++;rankOnly++;
 }
 // Truncated mutually orthogonal Gaussian canonical blocks. Seed coefficients 2^-n.
 // The full infinite tail inequality follows analytically, not by truncation.
 for(const rho of [.2,.5,.8,.95])for(const N of [0,1,2,4,8,16]){
   let g2=0,q2=0;for(let n=N+1;n<=64;n++){g2+=4**(-n);q2+=4**(-n)*rho**(2*n);}
   assert(Math.sqrt(q2/g2)<=rho**(N+1)+1e-12,"tail leakage");
   for(const a of [-1,0,.3,1]){
     // normalized tail component a, the exact low blocks are invariant
     assert(Math.abs(a)*Math.sqrt(q2/g2)<=rho**(N+1)*Math.abs(a)+1e-12,"uniform tail bound");tails++;
   }
 }
 // Spectral-bin construction for one self-adjoint contraction.
 let seed=20261201;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2**32;};
 for(const L of [2,4,8,16])for(let t=0;t<40;t++){
   const lambda=Array.from({length:51},()=>2*rnd()-1);
   const v=Array.from({length:51},()=>2*rnd()-1);
   const bin=lambda.map(x=>Math.min(L-1,Math.floor((x+1)*L/2)));
   // W spanned by bin-restricted seed. Orthogonal disjoint support blocks.
   for(let b=0;b<L;b++){
     const u=v.map((x,i)=>bin[i]===b?x:0);
     const un=norm(u);if(!un)continue;
     const Du=u.map((x,i)=>lambda[i]*x);
     const r=sub(Du,scale(u,dot(Du,u)/dot(u,u)));
     assert(norm(r)<=un/L+1e-10,"spectral bin");
   }
   spectral++;
 }
 return {blocks,rankOnly,tails,spectral};
}
console.log('PASS',run());

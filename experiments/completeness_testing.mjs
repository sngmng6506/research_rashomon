// Deterministic finite-support checks; no empirical performance claim.
function run(){
 const assert=(x,m)=>{if(!x)throw Error(m)};
 const close=(a,b)=>Math.abs(a-b)<1e-9*Math.max(1,Math.abs(a),Math.abs(b));
 let geometry=0,mixture=0,variance=0;
 for(let K=1;K<=4;K++)for(const a of [1/8,1/4,1/2]){
   const signs=Array.from({length:2**K},(_,i)=>Array.from({length:K},(_,j)=>(i>>j)&1?1:-1));
   const eps=1-a*a/2;
   for(const sig of signs){
     const rows=[];for(let j=0;j<K;j++)for(const s of [-1,1])for(const x of [-1,1]){
       const mu=a*s*sig[j];
       rows.push({j,s,x,mu,w:(1+x*mu)/(4*K)});
     }
     const E=f=>rows.reduce((v,z)=>v+z.w*f(z),0);
     const v=z=>2*(z.x-z.mu), pv=z=>2*(1-a*a)*z.x;
     assert(close(E(z=>z.x),0)&&close(E(z=>z.x*z.mu),a*a),"moments");
     assert(close(E(z=>v(z)**2),4*(1-a*a)),"full width");
     assert(close(E(z=>pv(z)**2),4*(1-a*a)**2),"small width");
     assert(close(E(z=>(v(z)-pv(z))**2),4*a*a*(1-a*a)),"residual");
     const small=z=>z.x-Math.sqrt(eps)*pv(z)/(2*(1-a*a));
     const full=z=>z.x-Math.sqrt(eps)*v(z)/(2*Math.sqrt(1-a*a));
     for(const f of [small,full]){
       const risk=E(z=>(z.x-f(z))**2);
       let swapped1=0,swapped2=0;
       for(const z of rows)for(const zp of rows){
         if(z.j===zp.j&&z.s===zp.s)swapped1+=z.w*zp.w*2*K*(z.x-f(zp))**2;
         if(z.x===zp.x)swapped2+=z.w*zp.w*2*(z.x-f(zp))**2;
       }
       assert(close(risk,eps)&&close(swapped1-swapped2,E(z=>v(z)*f(z))),"direct conditional switching");
     }
     assert(E(z=>v(z)*small(z))>0&&E(z=>v(z)*full(z))<0,"consensus loss");geometry++;
   }
   for(let n=2;n<=4;n++){
     let chi=0,mean=0,sq=0;
     const idx=[],bs=[];
     function rec(depth,p0,p1){
       if(depth===n){
         const lr=signs.reduce((sum,sig)=>sum+idx.reduce((prod,j,i)=>prod*(1+a*sig[j]*bs[i]),1),0)/signs.length;
         chi+=p0*(lr-1)**2;
         const sums=Array(K).fill(0),counts=Array(K).fill(0);
         for(let i=0;i<n;i++){sums[idx[i]]+=bs[i];counts[idx[i]]++;}
         const U=K*sums.reduce((acc,s,j)=>acc+s*s-counts[j],0)/(n*(n-1));
         mean+=p1*U;sq+=p1*U*U;
         return;
       }
       for(let j=0;j<K;j++)for(const b of [-1,1]){
         idx.push(j);bs.push(b);
         rec(depth+1,p0/(2*K),p1*(1+a*b)/(2*K));
         idx.pop();bs.pop();
       }
     }
     rec(0,1,1);
     const exact=signs.reduce((s,sig)=>s+Math.pow(1+a*a*sig.reduce((u,x)=>u+x,0)/K,n),0)/signs.length-1;
     assert(close(chi,exact)&&chi<=Math.expm1(n*n*a**4/(2*K))+1e-9,"mixture bound");mixture++;
     const expectedVar=4*(a*a-a**4)/n+2*(K-2*a*a+a**4)/(n*(n-1));
     assert(close(mean,a*a)&&close(sq-mean*mean,expectedVar),"collision variance");variance++;
   }
 }
 return {geometry,mixture,variance};
}
console.log('PASS',run());

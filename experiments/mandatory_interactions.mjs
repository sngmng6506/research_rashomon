// Finite-cube projection and conditional switching identities. No empirical benchmark.
function run(){
 const assert=(x,m)=>{if(!x)throw Error(m)};
 const close=(a,b)=>Math.abs(a-b)<1e-9*Math.max(1,Math.abs(a),Math.abs(b));
 const pop=x=>{let n=0;while(x){x&=x-1;n++}return n};
 const chi=(x,s)=>pop(x&s)%2?-1:1;
 let projection=0,operator=0,consensus=0,dimensions=0;
 for(let d=3;d<=7;d++){
   const N=2**d,all=N-1;
   for(const rho of [.125,.5,.75]){
     const p=x=>(1+rho*chi(x,all))/N;
     const E=f=>Array.from({length:N},(_,x)=>p(x)*f(x)).reduce((a,b)=>a+b,0);
     const v=x=>2*(chi(x,1)-rho*chi(x,all^1));
     const pv=x=>2*(1-rho*rho)*chi(x,1);
     assert(close(E(x=>v(x)**2),4*(1-rho*rho)),"norm");
     for(let S=0;S<N;S++){
       if(S!==all)assert(close(E(x=>chi(x,S)),S===0?1:0),"proper moments");
       if(pop(S)<=d-2)assert(close(E(x=>(v(x)-pv(x))*chi(x,S)),0),"projection");
       for(let j=0;j<d;j++){
         const bit=1<<j;
         const f=x=>chi(x,S),T=x=>(p(x)*f(x)+p(x^bit)*f(x^bit))/(p(x)+p(x^bit));
         for(let x=0;x<N;x++){
           assert(close(T(x),(S&bit)?rho*chi(x,S^all):f(x)),"operator");
           operator++;
         }
       }
     }
     const eps=1-rho*rho/2;
     const f1=x=>chi(x,1)-Math.sqrt(eps)*pv(x)/(2*(1-rho*rho));
     const f2=x=>chi(x,1)-Math.sqrt(eps)*v(x)/(2*Math.sqrt(1-rho*rho));
     for(const f of [f1,f2]){
       const risk=E(x=>(chi(x,1)-f(x))**2);
       const sw=j=>E(x=>{const y=x^(1<<j);return (p(x)*(chi(x,1)-f(x))**2+p(y)*(chi(x,1)-f(y))**2)/(p(x)+p(y))});
       assert(close(risk,eps)&&close(sw(0)-sw(1),E(x=>v(x)*f(x))),"switch and attainable risk");
     }
     assert(E(x=>v(x)*f1(x))>0&&E(x=>v(x)*f2(x))<0,"consensus");consensus++;
     projection++;
   }
   // For each parity law on any >=3 subset A, and any distinguished j in A,
   // verify the required complement and the gap for a common monomial space
   // W = main effects + even-order proper interactions.
   const W=Array.from({length:N},(_,s)=>s).filter(s=>pop(s)<=1||(pop(s)%2===0&&s!==all));
   const Wset=new Set(W);
   const missing=new Set();
   for(let A=1;A<N;A++)if(pop(A)>=3)for(let j=0;j<d;j++)if(A&(1<<j)){
     const S=A^(1<<j),rho=.5;
     const p=x=>(1+rho*chi(x,A))/N;
     const E=f=>Array.from({length:N},(_,x)=>p(x)*f(x)).reduce((a,b)=>a+b,0);
     const v=x=>2*(chi(x,1<<j)-rho*chi(x,S));
     if(!Wset.has(S)){
       missing.add(S);
       const pv=x=>2*(1-rho*rho)*chi(x,1<<j);
       for(const U of W)assert(close(E(x=>(v(x)-pv(x))*chi(x,U)),0),"common class projection");
       const gap=2*(Math.sqrt(1-rho*rho)-(1-rho*rho));
       const C=rho*rho*(1-rho)/Math.sqrt(1-rho*rho);
       assert(gap>=C,"dimension inequality");
     }
     dimensions++;
   }
   assert(missing.size===N-1-W.length,"trace count");
 }
 return {projection,operator,consensus,dimensions};
}
console.log('PASS',run());

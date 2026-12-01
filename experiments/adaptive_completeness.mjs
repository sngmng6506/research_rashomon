// Deterministic weighted projection and exact finite posterior enumeration (floating arithmetic).
function run(){
 const assert=(x,m)=>{if(!x)throw Error(m)};
 const pop=x=>{let n=0;while(x){x&=x-1;n++;}return n;};
 const chi=(x,s)=>pop(x&s)%2?-1:1;
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
 const scale=(a,k)=>a.map(x=>x*k);
 const sub=(a,b)=>a.map((x,i)=>x-b[i]);
 let state=20261201;const rnd=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/2**32;};
 let geometry=0,lists=0,likelihoods=0,posterior=0;
 for(let d=4;d<=6;d++){
   const N=2**d,S=Array.from({length:N},(_,i)=>i).filter(s=>!(s&1)&&pop(s)>=2);
   const unit=i=>Array.from({length:N},(_,j)=>i===j?1:0);
   const base=[unit(0),...Array.from({length:d},(_,j)=>unit(1<<j))];
   for(const rho of [.2,.5,.8])for(const q of [1,2,3]){
     const w=base.slice();
     for(let k=0;k<q;k++){
       let v=Array.from({length:N},()=>rnd()-.5);
       for(const u of w)v=sub(v,scale(u,dot(v,u)));
       const n=Math.sqrt(dot(v,v));assert(n>1e-8,"rank");w.push(scale(v,1/n));
     }
     const C=rho*rho*(1-rho)/Math.sqrt(1-rho*rho),eta=C/2;
     let count=0,total=0;
     for(const s of S){
       const proj=w.reduce((a,u)=>a+u[s]**2,0);total+=proj;
       if(proj>=.5-1e-10)count++;
       const A=s|1;
       const ip=(a,b)=>dot(a,b)+rho*a.reduce((sum,x,i)=>sum+x*b[i^A],0);
       const basis=[];
       for(let v of w){for(const u of basis)v=sub(v,scale(u,ip(v,u)));basis.push(scale(v,1/Math.sqrt(ip(v,v))));}
       const v=sub(scale(unit(1),2),scale(unit(s),2*rho));
       const gap=2*Math.sqrt(1-rho*rho)-Math.sqrt(Math.max(0,basis.reduce((a,u)=>a+ip(v,u)**2,0)));
       assert(gap+1e-9>=C*(1-proj),"PFI deficit lower bound");
       if(gap<=eta)assert(proj>=.5-1e-9,"list inclusion");
       geometry++;
     }
     assert(total<=q+1e-9&&count<=2*q,"trace list capacity");lists++;
   }
 }
 // Enumerate full small sample spaces; likelihood ranking equals score ranking.
 for(let d of [4,5]){
   const N=2**d,S=Array.from({length:N},(_,i)=>i).filter(s=>!(s&1)&&pop(s)>=2),M=S.length;
   for(const rho of [.25,.5])for(let n=0;n<=2;n++){
     let mass=0;const success=Array(M).fill(0);
     const rows=[];
     function rec(k){
       if(k<n){for(let x=0;x<N;x++){rows.push(x);rec(k+1);rows.pop();}return;}
       const a=S.map(s=>({score:rows.reduce((u,x)=>u+chi(x,s|1),0),lik:rows.reduce((u,x)=>u*(1+rho*chi(x,s|1)),1)}));
       a.sort((x,y)=>y.score-x.score);
       for(let i=1;i<M;i++)assert(a[i-1].lik>=a[i].lik-1e-12,"likelihood order");
       const scale=1/(M*N**n);let accum=0;
       for(let i=0;i<M;i++){accum+=a[i].lik;success[i]+=scale*accum;}
       mass+=scale*accum;likelihoods++;
     }
     rec(0);assert(Math.abs(mass-1)<1e-9,"mixture normalizes");
     const kappa=((1+rho)*Math.log(1+rho)+(1-rho)*Math.log(1-rho))/2;
     for(let q=1;q<=M;q++){
       assert(success[q-1]>=q/M-1e-9,"posterior optimum");
       if(q<M)assert(success[q-1]*Math.log(M/q)<=n*kappa+Math.log(2)+1e-9,"list Fano");
       if(n===0)assert(Math.abs(success[q-1]-q/M)<1e-9,"no-data exact tradeoff");
       posterior++;
     }
   }
 }
 return {geometry,lists,likelihoods,posterior};
}
console.log('PASS',run());

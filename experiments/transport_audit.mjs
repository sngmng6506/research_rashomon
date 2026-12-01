// Integer arithmetic on denominator-256 populations; no empirical ML benchmark.
function run(){
 const xs=[];for(const a of [-1,0,1])for(const b of [-1,0,1])xs.push([a,b]);
 const check=(x,msg)=>{if(!x)throw Error(msg)};
 const p=xs.map(([a,b])=>(a===0?2:1)*(b===0?2:1)*16); // denominator 256
 const N=256;
 const pred=(i,x)=>i===0?2*x[0]+x[1]:i===1?4*x[0]+x[1]:2*x[0]+5*x[1]; // twice predictions
 function stats(q,full=true){
   const L=[0,0,0], I=[[0,0],[0,0],[0,0]], joint={};
   for(let j=0;j<9;j++){const x=xs[j],y=pred(0,x),ls=[0,1,2].map(i=>(y-pred(i,x))**2);
     for(let i=0;i<3;i++)L[i]+=q[j]*ls[i];
     const key=ls.join(",");joint[key]=(joint[key]||0)+q[j];
     if(full)for(let k=0;k<9;k++)for(let i=0;i<3;i++)for(let g=0;g<2;g++){
       const z=x.slice();z[g]=xs[k][g];I[i][g]+=q[j]*q[k]*((y-pred(i,z))**2-ls[i]);
     }
   }return {L,I,joint};
 }
 const base=stats(p),gap0=base.I[0][0]-base.I[0][1];
 check(gap0===3*N*N,"baseline margin");
 let cases=0;
 function verify(q,k){
   const s=stats(q);
   check(s.L.every((v,i)=>v===base.L[i]),"loss preservation");
   check(Object.keys(base.joint).every(x=>base.joint[x]===s.joint[x]),"loss law preservation");
   const m1=q.reduce((v,w,i)=>v+w*xs[i][0],0),m2=q.reduce((v,w,i)=>v+w*xs[i][1],0);
   const g=s.I[0][0]-s.I[0][1];
   check(g-gap0===-8*m1*m1+2*m2*m2,"quadratic identity");
   check(s.I[1][0]-s.I[1][1]>g,"unique active");
   check(Math.abs(g-gap0)<=32*k*k,"bound");cases++;
   return g-gap0;
 }
 for(let k=1;k<=32;k++){let q=p.slice();q[1]-=k;q[7]+=k;check(verify(q,k)===-32*k*k,"sharpness");}
 // All one-unit and two-unit movements within identical loss cells, including opposing moves.
 const moves=[];for(let i=0;i<9;i++)for(let j=0;j<9;j++)if(i!==j&&xs[i].every((x,k)=>x*x===xs[j][k]*xs[j][k]))moves.push([i,j]);
 for(const [i,j] of moves){let q=p.slice();q[i]--;q[j]++;verify(q,1);
 for(const [a,b] of moves){let r=q.slice();r[a]--;r[b]++;const k=r.reduce((s,x,l)=>s+Math.abs(x-p[l]),0)/2;verify(r,k);}}
 // Membership alone allows linear drift. Move mass (0,0) -> (1,0).
 for(let k=1;k<=32;k++){const q=p.slice();q[4]-=k;q[7]+=k;const s=stats(q);check(s.L[1]/(4*N)<.75&&s.L[2]/(4*N)>.75,"membership");
 check(s.I[0][0]-s.I[0][1]-gap0===8*k*N-8*k*k,"linear drift");}
 return {lossPreservingCases:cases,membershipOnlyCases:32};
}
console.log('PASS',run());

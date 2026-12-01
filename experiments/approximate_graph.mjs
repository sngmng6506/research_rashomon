// Deterministic exact finite-support sums with floating-point projections; no empirical benchmark.
function run(){
 const assert=(v,m)=>{if(!v)throw Error(m)};
 const dot=(p,a,b)=>a.reduce((s,x,i)=>s+p[i]*x*b[i],0);
 const scale=(a,k)=>a.map(x=>x*k),sub=(a,b)=>a.map((x,i)=>x-b[i]);
 const pop=x=>{let n=0;while(x){x&=x-1;n++}return n};
 const chi=(x,s)=>pop(x&s)%2?-1:1;
 let configs=0,witnesses=0,contrasts=0,spectators=0,certificates=0;
 function basis(p,vs){const w=[];for(let v of vs){for(const u of w)v=sub(v,scale(u,dot(p,u,v)));const n=Math.sqrt(dot(p,v,v));if(n>1e-10)w.push(scale(v,1/n));}return w;}
 function gap(p,v,w){const n=Math.sqrt(dot(p,v,v)),a=Math.sqrt(w.reduce((s,u)=>s+dot(p,v,u)**2,0));return Math.max(0,n-a);}
 function law(d,h,J){const N=2**d, p=Array.from({length:N},(_,x)=>Math.exp(h*Array.from({length:d},(_,j)=>chi(x,1<<j)).reduce((a,b)=>a+b,0)+J*Array.from({length:d-1},(_,j)=>chi(x,3<<j)).reduce((a,b)=>a+b,0)));const z=p.reduce((a,b)=>a+b,0);return p.map(x=>x/z);}
 for(let d=3;d<=8;d++)for(const h of [.3,.8])for(const J of [.025,.05,.1,.2,.4]){
   const N=2**d,p=law(d,h,J),mon=s=>Array.from({length:N},(_,x)=>chi(x,s)),vs=[mon(0),...Array.from({length:d},(_,j)=>mon(1<<j))],w=basis(p,vs);
   const mu=Array.from({length:d},(_,j)=>Array.from({length:N},(_,x)=>Math.tanh(h+J*((j>0?chi(x,1<<(j-1)):0)+(j<d-1?chi(x,1<<(j+1)):0)))));
   const r=mu.map((v,j)=>sub(vs[j+1],v)),H=h+2*J,s=1/Math.cosh(H),gamma=(1-Math.tanh(H))**2;
   const c=(Math.tanh(h+2*J)+Math.tanh(h-2*J)-2*Math.tanh(h))/4;
   for(let j=1;j<d-1;j++){
     const D=gap(p,scale(r[j],2),w);
     assert(D+1e-12>=gamma*c*c && D<=8*c*c/s**3+1e-12,"quartic bounds");
     witnesses++;
   }
   for(let i=0;i<d;i++)for(let j=i+1;j<d;j++)for(const [a,b] of [[1,1],[.3,-1],[1,0],[-.2,.7]]){
     let m=sub(scale(vs[i+1],a),scale(vs[j+1],-b));const norm=Math.sqrt(dot(p,m,m)); 
     const u=scale(sub(scale(r[i],a),scale(r[j],b)),1/norm);
     const D=gap(p,scale(u,2),w);
     assert(D<=8*c*c/s**3+1e-11,"uniform pair upper");
     const A=Math.sqrt(w.reduce((t,z)=>t+dot(p,u,z)**2,0));
     const E=(Math.abs(a)+Math.abs(b))*Math.abs(c)/norm;
     assert(D<=2*(Math.sqrt(A*A+E*E)-A)+1e-11,"quadratic certificate");
     contrasts++;certificates++;
   }
   configs++;
 }
 const p3=law(3,.8,.3),r3=Array.from({length:8},(_,x)=>chi(x,2)-Math.tanh(.8+.3*(chi(x,1)+chi(x,4))));
 const w3=basis(p3,[0,1,2,4].map(s=>Array.from({length:8},(_,x)=>chi(x,s))));
 const baseline=gap(p3,scale(r3,2),w3);assert(baseline>0,"local gap");
 for(let k=1;k<=5;k++){
   const d=k+2,N=2**d,p=Array.from({length:N},(_,x)=>p3[x&7]/(2**(k-1)));
   const R=(N-1)^7;
   const v=Array.from({length:N},(_,x)=>2*r3[x&7]*chi(x,R));
   const vs=Array.from({length:N},(_,s)=>s).filter(s=>pop(s)<=k).map(s=>Array.from({length:N},(_,x)=>chi(x,s)));
   const w=basis(p,vs);
   assert(Math.abs(gap(p,v,w)-baseline)<1e-10,"spectator tensor identity");spectators++;
 }
 return {configs,witnesses,contrasts,spectators,certificates,baseline};
}
console.log('PASS',run());

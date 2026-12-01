// Deterministic Gaussian covariance algebra; no fitted model or sampling.
function run(){
 const ok=(v,m)=>{if(!v)throw Error(m)};
 const near=(a,b)=>Math.abs(a-b)<=1e-7*Math.max(1,Math.abs(a),Math.abs(b));
 let seed=20261210;const rng=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed+.5)/2**32};
 const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
 const mul=(A,x)=>A.map(a=>dot(a,x));
 function inv(A){const n=A.length,M=A.map((r,i)=>[...r,...Array.from({length:n},(_,j)=>+(i===j))]);for(let j=0;j<n;j++){let k=j;for(let i=j+1;i<n;i++)if(Math.abs(M[i][j])>Math.abs(M[k][j]))k=i;[M[k],M[j]]=[M[j],M[k]];const v=M[j][j];ok(Math.abs(v)>1e-14,"singular");M[j]=M[j].map(x=>x/v);for(let i=0;i<n;i++)if(i!==j){const w=M[i][j];M[i]=M[i].map((x,k)=>x-w*M[j][k]);}}return M.map(r=>r.slice(n));}
 function verify(H,h,V){const n=h.length,S=inv(H),b=mul(S,h),W=dot(h,b);ok(W<=V+1e-7,"variance cap");for(let i=0;i<n;i++){ok(near(H[i][i],h[i])&&near(dot(H[i],b),h[i]),"residual variance/covariance");for(let j=0;j<n;j++)ok(near(dot(H[i],S.map(r=>r[j])),+(i===j)),"innovation independence");}
 return W;}
 function threshold(H,h,i,j){return (h[i]-h[j])**2/(h[i]+h[j]-2*H[i][j]);}
 function bounds(h,V,i,j){const a=Math.sqrt(V-h[i]),b=Math.sqrt(V-h[j]),p=a*b/V,r=Math.sqrt((1-a*a/V)*(1-b*b/V));return [a*a+b*b-2*a*b*(p+r),a*a+b*b-2*a*b*(p-r)];}
 let designs=0,realizations=0,edgeChecks=0,queryChecks=0;const rows=[];
 for(const d of [2,3,4,6,8,12])for(let t=0;t<15;t++){
   const V=3,h=Array.from({length:d},(_,i)=>.2+2.5*(i+.15+.6*rng())/d),s=h.map(x=>Math.sqrt(x*(1-x/V)));
   const adj=Array.from({length:d-1},(_,i)=>bounds(h,V,i,i+1));
   const L=Math.min(...adj.map(x=>x[0])),U=Math.min(...adj.map(x=>x[1]));
   const j=adj.findIndex(x=>x[0]===L);
   const make=(sign,delta)=>h.map((a,i)=>h.map((b,k)=>a*b/V+(1-delta)*sign[i]*sign[k]*s[i]*s[k]+(i===k?delta*s[i]**2:0)));
   for(const delta of [.1,.01,.001,.0001]){
     const plus=make(h.map(()=>1),delta),minus=make(h.map((_,i)=>i===j+1?-1:1),delta);
     for(const H of [plus,minus]){verify(H,h,V);realizations++;
       for(let i=0;i<d;i++)for(let k=i+1;k<d;k++){const b=bounds(h,V,i,k),z=threshold(H,h,i,k);ok(z>=b[0]-1e-8&&z<=b[1]+1e-8,"pair bounds");edgeChecks++;}
     }
     const P=Math.min(...adj.map((_,i)=>threshold(plus,h,i,i+1))),M=Math.min(...adj.map((_,i)=>threshold(minus,h,i,i+1)));
     ok(M>=L-1e-8&&P<=U+1e-8,"global bounds");
     if(delta===.0001){ok(Math.abs(P-U)<.02&&Math.abs(M-L)<.02,"approaching sharp endpoints");if(t===0)rows.push({d,V,h,L,U,nearLower:M,nearUpper:P});}
   }designs++;
 }
 const queryRows=[];
 for(const d of [2,3,4,8,16,32]){
   const tau=.1,h=[1];while(h.length<d){const a=h.at(-1);h.push(a+tau/2+Math.sqrt(tau*tau+8*tau*a)/2);}
   const V=2*h.reduce((s,v)=>s+v,0),H=h.map((x,i)=>h.map((_,j)=>i===j?x:0));
   const kappa=Math.min(.2,...h.slice(1).map((x,i)=>.5*Math.sqrt(x*h[i])/(x+h[i])));
   const eps=(tau+tau/(1+kappa))/2;
   verify(H,h,V);realizations++;
   ok(h.slice(1).every((_,i)=>near(threshold(H,h,i,i+1),tau)),"baseline adjacent");
   for(let i=0;i<d-1;i++){
     const A=H.map(r=>r.slice());A[i][i+1]=A[i+1][i]=-kappa*(h[i]+h[i+1])/2;
     verify(A,h,V);realizations++;
     ok(threshold(A,h,i,i+1)<eps&&eps<tau,"changed verdict");queryChecks++;
   }
   // Every single cross-moment is necessary for all pair thresholds across all eps.
   for(let i=0;i<d;i++)for(let j=i+1;j<d;j++){
     const A=H.map(r=>r.slice());A[i][j]=A[j][i]=.1*Math.sqrt(h[i]*h[j]);
     verify(A,h,V);realizations++;
     ok(threshold(A,h,i,j)>threshold(H,h,i,j),"threshold changes");queryChecks++;
   }
   queryRows.push({d,adjacent:d-1,allPairs:d*(d-1)/2,tau,eps,kappa});
 }
 return {seed:20261210,designs,realizations,edgeChecks,queryChecks,rows,queryRows};
}
console.log(JSON.stringify(run(),null,2));

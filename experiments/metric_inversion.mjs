// Exact Gaussian probability evaluations and deterministic finite-vector identities.
function run(){
 const ok=(v,msg)=>{if(!v)throw Error(msg)};
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
 const lams=[0,.25,.5,.75,1], models=[[2,1],[1.9,1],[2.1,1],[2,.9],[2,1.1]];
 const laws=[{name:"normal",delta:0,sigma:1},{name:"moderate",delta:.05,sigma:.2},{name:"heavy",delta:.001,sigma:.001}];
 const rows=[];let checks=0;
 function fs(b,c,v){
  // For centered Gaussian, P(sign(z)=sign(D)) = 1/2+asin(corr)/pi.
  const zvar=b[0]**2*v+b[1]**2,dvar=c[0]**2*v+c[1]**2;
  const corr=(b[0]*c[0]*v+b[1]*c[1])/Math.sqrt(zvar*dvar);
  return .5+Math.asin(Math.max(-1,Math.min(1,corr)))/Math.PI;
 }
 for(const law of laws){
  const {delta,sigma}=law,V=delta===0?1:(1-(1-delta)*sigma*sigma)/delta;
  ok(Math.abs((1-delta)*sigma*sigma+delta*V-1)<1e-12,"standardization");
  for(const b of models){
   ok((b[0]-2)**2+(b[1]-1)**2<=.01+1e-12,"Rashomon");
   const c0=[b[0],-b[1]],c1=b.map(x=>x*(b[0]-b[1])/(b[0]+b[1]));
   let prev=-1;
   for(const lam of lams){
    const c=c0.map((x,i)=>(1-lam)*x+lam*c1[i]);
    const score=lam===1?1:(1-delta)*fs(b,c,sigma*sigma)+delta*fs(b,c,V);
    const mse=4*lam*lam*(b[0]*b[1]/(b[0]+b[1]))**2;
    ok(score+1e-10>=prev,"monotone metric");prev=score;
    for(const x of [[.1,1],[1,-3],[-3,2],[0,0],[5,0]]){
     const f=dot(b,x),phi=b.map((z,i)=>z*x[i]),a=phi.map((z,i)=>(1-lam)*z+lam*b[i]*f/(b[0]+b[1]));
     ok(Math.abs(a[0]+a[1]-f)<1e-12,"efficiency");
     ok(Math.abs(dot(c,x)-(a[0]-a[1]))<1e-12,"contrast");
     if(lam===1&&Math.abs(f)>1e-10)ok(Math.abs(a[0])>Math.abs(a[1]),"perfect MR1");
     checks++;
    }
    rows.push({law:law.name,b,lambda:lam,fs:score,fsRank:2*score-1,shapMSE:mse,matchedRemovalMSE:mse});
   }
  }
 }
 // General d: pointwise identities, no distributional Monte Carlo.
 let general=0;
 for(let d=2;d<=12;d++){
  const b=Array.from({length:d},(_,i)=>d-i),sum=b.reduce((s,x)=>s+x,0);
  const ss=dot(b,b),formula=ss-2*b.reduce((s,x)=>s+x**3,0)/sum+ss*ss/sum**2;
  let exact=0;
  for(let j=0;j<d;j++)for(const sign of [-1,1]){
   const x=b.map((_,i)=>i===j?sign*Math.sqrt(d):0),f=dot(b,x),phi=b.map((v,i)=>v*x[i]),a=b.map(v=>v*f/sum);
   exact+=a.reduce((s,v,i)=>s+(v-phi[i])**2,0)/(2*d);
   ok(Math.abs(a.reduce((s,v)=>s+v,0)-f)<1e-10,"efficiency d");
   if(f!==0)for(let i=0;i<d-1;i++)ok(Math.abs(a[i])>Math.abs(a[i+1]),"MR1 all ranks");
   general++;
  }
  ok(Math.abs(exact-formula)<1e-8,"general MSE");
 }
 return {checks,general,rows};
}
console.log(JSON.stringify(run(),null,2));

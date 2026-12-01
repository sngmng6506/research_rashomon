// Finite-law primal/dual checks and exact integrated continuous-law witness costs.
function run(){
 const check=(b,m)=>{if(!b)throw Error(m)};
 const kl=(q,m)=>q*Math.log(q/m)+(1-q)*Math.log((1-q)/(1-m));
 const logit=m=>Math.log(m/(1-m));
 const x=[[0,0],[1,0],[0,1],[1,1]],p=[3/16,1/16,9/16,3/16];
 const E=a=>a.reduce((s,z,i)=>s+p[i]*z,0);
 let dual=0,local=0,spikes=0;const results=[];
 for(const eta of [.005,.02,.1,.25,.4]){
  const m=[eta,eta,eta,1-eta],d=x.map(z=>(1-2*eta)*(.75*z[0]-.25*z[1]));
  const I=E(d.map((v,i)=>v*v/(m[i]*(1-m[i]))));
  for(const sign of [1,-1]){
   const v=d.map(z=>sign*z),R=Math.max(...v.map((z,i)=>z>=0?z/(1-m[i]):-z/m[i]));
   const right=(1-1e-10)/R,q=t=>m.map((z,i)=>z+t*v[i]),cost=t=>E(q(t).map((z,i)=>kl(m[i],z)));
   for(const eps of [1e-8,1e-6,1e-4,.001,.01,.1].map(e=>Math.min(e,cost(right)/2))){
    let l=0,r=right;check(cost(r)>eps,"bracket");
    for(let k=0;k<100;k++){const t=(l+r)/2;if(cost(t)<eps)l=t;else r=t;}
    const t=(l+r)/2,qq=q(t),h=qq.map((z,i)=>logit(z)-logit(m[i]));
    const val=E(h.map((z,i)=>z*v[i])),H=E(qq.map((z,i)=>kl(z,m[i])));
    check(Math.abs(cost(t)-eps)<1e-8,"risk");
    check(Math.abs(val-(eps+H)/t)<1e-7*Math.max(1,val),"dual equality");
    if(eps===1e-8){check(Math.abs(val/Math.sqrt(2*eps*I)-1)<.02,"local");local++}
    dual++;
   }
  }
 }
 for(const power of [1,2])for(const eps of [.001,.01,.1])for(const a of [.1,.01,.001,.0001]){
  const out={power,eps,a};
  for(const [name,cell,coef] of [["decrease",1,.75],["increase",2,.25]]){
   // U density power*u^(power-1), eta=U/4.
   const mass=a**power,first=power*a**(power+1)/(power+1);
   const h=4*eps/(p[cell]*first);
   const bound=p[cell]*h*first/4,change=p[cell]*h*coef*(mass-first/2);
   check(Math.abs(bound-eps)<1e-12,"budget");
   check(Math.abs(change-4*eps*coef*((power+1)/(power*a)-.5))<1e-8*Math.max(1,change),"contrast");
   out[name]=change;spikes++;
  }
  results.push(out);
 }
 return {dual,local,spikes,results};
}
console.log(JSON.stringify(run(),null,2));

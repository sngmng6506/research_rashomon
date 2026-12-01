// Deterministic quadrature and exact population range checks.
function run(){
 const ok=(b,m)=>{if(!b)throw Error(m)};
 const b1=Math.sqrt(.55),b2=Math.sqrt(.45),C=.1,eps=.04;
 const ds=[2,5,10,20,50,100,200,500,1000],rows=[];
 function integral(a,b,d,n){
  const f=x=>Math.exp((d-1)/2*Math.log1p(-x*x));
  const h=(b-a)/n;let s=f(a)+f(b);for(let i=1;i<n;i++)s+=(i%2?4:2)*f(a+i*h);return s*h/3;
 }
 let quadrature=0,axes=0,projected=0;
 for(const d of ds){
  for(const t of [.25,.5,.75]){
   const p=integral(t,1,d,20000)/(2*integral(0,1,d,20000)),p2=integral(t,1,d,40000)/(2*integral(0,1,d,40000));
   ok(Math.abs(p/p2-1)<1e-6,"quadrature convergence");
   const n95=Math.log(.05)/Math.log1p(-p2);
   rows.push({d,t,p:p2,n95,miss1000:Math.exp(1000*Math.log1p(-p2))});quadrature++;
  }
 }
 // Exact comparison: coordinate extrema preserve every marginal but not joint contrast.
 const radius=.1/.85;
 for(let d=2;d<=100;d++){
  const b=Array.from({length:d},(_,i)=>i===0?b1:i===1?b2:0);
  const center=b.map(x=>x*x),all=[];
  for(let j=0;j<d;j++)for(const sign of [-1,1])all.push(center.map((v,i)=>v+(i===j?sign*radius*b[i]:0)));
  for(let i=0;i<d;i++){
   ok(Math.abs(Math.min(...all.map(v=>v[i]))-(center[i]-radius*b[i]))<1e-12,"marginal min");
   ok(Math.abs(Math.max(...all.map(v=>v[i]))-(center[i]+radius*b[i]))<1e-12,"marginal max");axes++;
  }
  ok(all.every(y=>y[0]>y[1]),"all axis models agree");
  const worst=center.map((v,i)=>v+radius*b[i]*(i===0?-b1:i===1?b2:0));
  ok(worst[0]<worst[1]&&Math.abs(worst[0]-worst[1]-(C-radius))<1e-12,"joint witness");
  ok(Math.abs(radius*radius*(b1*b1+b2*b2)-radius*radius)<1e-12,"risk");
  projected++;
 }
 return {quadrature,axes,projected,rows,axis:{eps:radius**2,sampledMin:C-radius*b1,trueMin:C-radius}};
}
console.log(JSON.stringify(run(),null,2));

// Finite-cube conditional and leading-degree checks; not an empirical ML benchmark.
function run(){
 const assert=(v,m)=>{if(!v)throw Error(m)};
 const close=(a,b,t=1e-10)=>Math.abs(a-b)<=t*Math.max(1,Math.abs(a),Math.abs(b));
 const pop=x=>{let n=0;while(x){x&=x-1;n++}return n};
 const chi=(x,s)=>pop(x&s)%2?-1:1;
 let conditional=0,propagation=0,rankWitness=0,local=0,zero=0;
 for(let d=3;d<=9;d++)for(const [h,J] of [[0,.7],[.5,.7],[.8,.8],[1,.9]]){
   const N=2**d;
   const coeff=Array.from({length:d},(_,j)=>{
     const neigh=[j-1,j+1].filter(i=>i>=0&&i<d);
     const mask=neigh.reduce((s,i)=>s|(1<<i),0), c=[];
     for(let S=mask;;S=(S-1)&mask){
       let a=0;
       for(let x=mask;;x=(x-1)&mask){a+=chi(x,S)*Math.tanh(h+J*neigh.reduce((s,i)=>s+chi(x,1<<i),0));if(x===0)break;}
       c.push([S,a/(2**neigh.length)]);if(S===0)break;
     }return c;
   });
   const unit=i=>{const a=Array(N).fill(0);a[1<<i]=1;return a};
   const T=(j,f)=>{
     const b=1<<j,o=Array(N).fill(0);
     for(let S=0;S<N;S++)if(f[S]!==0){
       if(!(S&b))o[S]+=f[S];
       else for(const [A,c] of coeff[j])o[(S^b)^A]+=f[S]*c;
     }return o;
   };
   const evalF=(f,x)=>f.reduce((s,a,i)=>s+a*chi(x,i),0);
   const c2=coeff[1].find(([s])=>s===5)[1];
   const u=Math.tanh(h),v=Math.tanh(2*J);
   assert(close(c2,-u*v*v*(1-u*u)/(2*(1-u*u*v*v))),"quadratic coefficient");
   const wt=x=>Math.exp(h*Array.from({length:d},(_,i)=>chi(x,1<<i)).reduce((s,x)=>s+x,0)+J*Array.from({length:d-1},(_,i)=>chi(x,3<<i)).reduce((s,x)=>s+x,0));
   for(let j=0;j<d;j++){
     const f=unit(j),t=T(j,f);
     for(let x=0;x<N;x++){
       const y=x^(1<<j);
       const expected=(wt(x)*chi(x,1<<j)+wt(y)*chi(y,1<<j))/(wt(x)+wt(y));
       assert(close(evalF(t,x),expected),"conditional expectation");conditional++;
     }
     assert(t.every((a,S)=>pop(S)<=2||a===0),"local degree");
     if(h===0){assert(t.every((a,S)=>pop(S)<=1||Math.abs(a)<1e-12),"zero field");zero++;}
     else if(j>0&&j<d-1){assert(Math.abs(t[(1<<(j-1))|(1<<(j+1))])>1e-4,"local pair");local++;}
   }
   if(h===0)continue;
   const masks=new Set();
   for(let a=0;a<d-2;a++)for(let dir of [1,-1]){
     const start=dir===1?a:d-1-a;
     let f=unit(start+dir),top=1<<(start+dir),power=1;
     for(let k=2;k<=d-1-a;k++){
       const j=start+dir*(k-1),outside=j+dir;
       const unchanged=T(outside,f);
       assert(f.every((x,i)=>close(x,unchanged[i])),"omitted coordinate");
       f=T(j,f);top=(top^(1<<j))^(1<<(j-1))^(1<<(j+1));power*=c2;
       assert(pop(top)===k,"top degree");
       assert(Math.abs(f[top]-power)<1e-10*Math.abs(power)+1e-15,"top coefficient");
       for(let S=0;S<N;S++)if(pop(S)>=k&&S!==top)assert(Math.abs(f[S])<1e-12,"unique highest monomial");
       masks.add(top);propagation++;
     }
   }
   assert(masks.size===(d-2)**2,"distinct leading masks");rankWitness++;
 }
 return {conditional,propagation,rankWitness,local,zero};
}
console.log('PASS',run());

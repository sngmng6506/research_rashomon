// Locked protocol: research/DIRECTION_SELECTION_PROTOCOL.md
function run(){
 const seed=20261209,N=20000,alpha=.05;
 let state=seed,spare=null;
 function rng(){state=(Math.imul(1664525,state)+1013904223)>>>0;return (state+.5)/4294967296}
 function normal(){if(spare!==null){const z=spare;spare=null;return z}const a=Math.sqrt(-2*Math.log(rng())),b=2*Math.PI*rng();spare=a*Math.sin(b);return a*Math.cos(b)}
 const thresholds=[[1,3.841458820694124,1.959963984540054],[2,5.991464547107979,2.2364766445577895],[8,15.50731305586545,2.727007896719966],[32,46.19425952027847,3.155609477629512],[128,155.40472085148204,3.5396562098881996]];
 const methods=["norm","split","max","naive","oracle"];
 const rows=[];let checks=0;
 for(const [q,chi,critMax] of thresholds)for(const lambda of [0,4,16,64])for(const law of lambda===0?["null"]:["dense","sparse"]){
  const mu=Array.from({length:q},(_,i)=>law==="sparse"?(i===0?Math.sqrt(lambda/2):0):Math.sqrt(lambda/(2*q)));
  const u=Array.from({length:q},(_,i)=>law==="sparse"||law==="null"?+(i===0):1/Math.sqrt(q));
  const count=Object.fromEntries(methods.map(m=>[m,0]));let diff=0,diffSq=0;
  for(let k=0;k<N;k++){let trainNorm=0,trainDot=0,norm=0,max=0,oracle=0;for(let j=0;j<q;j++){
    const x=mu[j]+normal(),y=mu[j]+normal(),z=(x+y)/Math.SQRT2;
    trainNorm+=x*x;trainDot+=x*y;norm+=z*z;max=Math.max(max,Math.abs(z));oracle+=u[j]*z;
   }
   const decisions={norm:norm>chi,split:trainDot/Math.sqrt(trainNorm)>1.6448536269514722,max:max>critMax,naive:norm>3.841458820694124,oracle:Math.abs(oracle)>1.959963984540054};
   for(const m of methods)count[m]+=+decisions[m];
   const a=+decisions.norm- +decisions.split;diff+=a;diffSq+=a*a;
  }
  const rates=Object.fromEntries(methods.map(m=>[m,count[m]/N]));
  if(lambda===0)for(const m of ["norm","split","max","oracle"]){if(Math.abs(rates[m]-alpha)>5*Math.sqrt(alpha*(1-alpha)/N)+.0001)throw Error("null size");checks++}
  rows.push({q,lambda,law,rates,counts:count,normMinusSplit:diff/N,pairedSE:Math.sqrt((diffSq/N-(diff/N)**2)/(N-1))});
 }
 return {seed,N,alpha,checks,rows};
}
console.log(JSON.stringify(run(),null,2));

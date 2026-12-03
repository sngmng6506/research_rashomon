// Exact integer tests for the partial-ANOVA energy interval.
import assert from "node:assert/strict";
let checks=0, cases=0, strictGain=0;
const d=3, N=(1<<d)-1;
for(let known=0;known<(1<<N);known++){
  for(let e=0;e<(1<<N);e++){
    const energy=Array.from({length:N},(_,a)=>(e>>a)&1);
    const missing=energy.reduce((s,v,a)=>s+(((known>>a)&1)?0:v),0);
    for(let i=0;i<d;i++)for(let j=i+1;j<d;j++){
      const c=Array.from({length:N},(_,a)=>(((a+1)>>i)&1)-(((a+1)>>j)&1));
      const obs=energy.reduce((s,v,a)=>s+(((known>>a)&1)?v*c[a]:0),0);
      const truth=energy.reduce((s,v,a)=>s+v*c[a],0);
      const unknown=c.filter((_,a)=>!((known>>a)&1));
      const lo=obs+missing*Math.min(0,...unknown);
      const hi=obs+missing*Math.max(0,...unknown);
      assert.ok(lo<=truth&&truth<=hi);checks++;
      assert.ok(obs-missing<=lo&&hi<=obs+missing);checks++;
      // Endpoint witnesses: allocate all allowed residual energy to one component,
      // or to observation noise (zero contribution). These need not be binary energies.
      const possible=[obs,...unknown.map(v=>obs+missing*v)];
      assert.equal(lo,Math.min(...possible));checks++;
      assert.equal(hi,Math.max(...possible));checks++;
      if(lo>0||hi<0){assert.equal(Math.sign(truth),lo>0?1:-1);checks++;
        if(Math.abs(obs)<=missing)strictGain++;
      }
      cases++;
    }
  }
}
console.log(JSON.stringify({cases,checks,strictGain}));

// Deterministic exact finite-population donor enumeration and analytic profile checks.
function run(){
 const ok=(c,m)=>{if(!c)throw Error(m)};
 const close=(a,b)=>Math.abs(a-b)<=1e-9*Math.max(1,Math.abs(a),Math.abs(b));
 const atoms=[];for(const x of [-1,1])for(const y of [-1,1])for(const n of [-1,1])atoms.push([x,y,n]);
 const pred=(b,x,y)=>b[0]*x+b[1]*y+b[2]*x*y;
 function exact(m,b){let orig=0,s1=0,s2=0,s12=0;for(const [x,y,n] of atoms){const z=pred(m,x,y)+n;orig+=(z-pred(b,x,y))**2/8;for(const [u,v] of atoms){s1+=(z-pred(b,u,y))**2/64;s2+=(z-pred(b,x,v))**2/64;s12+=(z-pred(b,u,v))**2/64;}}return {excess:orig-1,fis:s12-s1-s2+orig};}
 function risk(m,b){return b.reduce((s,v,i)=>s+(v-m[i])**2,0);}
 function budget(a,c,p){return a*a*(p<=.25?1-2*p:2*(Math.sqrt(p)-1)**2)+c*c*(p-1)**2;}
 let momentChecks=0,thresholdChecks=0,profileChecks=0,matchChecks=0;
 const cases=[];
 for(const [a,b,c] of [[1,1,.2],[1,2,.4],[.5,1,.1],[2,2,1],[1,1,-.2]]){
  const m=[a,b,c],lower=c*c,upper=c*c+Math.min(a*a,b*b),eps=(lower+upper)/2;
  const alt=[a,b,c-Math.sign(c)*Math.sqrt(eps)],mask=[a*(1+Math.sqrt(eps/(a*a+c*c))),b,c*(1+Math.sqrt(eps/(a*a+c*c)))];
  const f=exact(m,alt),g=exact(m,mask);
  ok(close(f.excess,eps)&&close(g.excess,eps)&&f.fis>0&&g.fis<0,"matched risk");
  matchChecks++;
  const zero=a<=b?[0,b,0]:[a,0,0];
  const q=exact(m,zero);ok(close(q.excess,upper)&&close(q.fis,0),"threshold attained");thresholdChecks++;
  for(let i=-20;i<=20;i++)for(let j=-20;j<=20;j++){
    const u=i/10,v=j/10,coef=[a*u,b*v,c*u*v],r=exact(m,coef);
    ok(close(r.excess,risk(m,coef))&&close(r.fis,-2*c*c*u*v),"moment formula");
    if(u*v<=0){ok(r.excess>=upper-1e-10,"threshold");thresholdChecks++;}
    if(r.excess<=eps+1e-10)ok(r.fis<0,"all feasible grid masks negative");
    momentChecks++;
  }
  cases.push({a,b,c,fullZeroCost:lower,maskZeroCost:upper,ratio:upper/lower,matchedRisk:eps,fullWitnessFIS:f.fis,maskWitnessFIS:g.fis});
 }
 for(const a of [.5,1,2])for(const c of [.1,.2,1])for(let j=-20;j<=40;j++){
   const p=j/20;
   const t=p<=.25?1:2*Math.sqrt(p);
   const root=Math.sqrt(Math.max(0,t*t-4*p));
   const u=(t+root)/2,v=(t-root)/2;
   const m=[a,a,c],coef=[a*u,a*v,c*u*v];
   ok(close(u*v,p)&&close(risk(m,coef),budget(a,c,p)),"profile attainment");
   for(let k=1;k<=20;k++){const x=k/7*(k%2?1:-1),y=p/x;ok(risk(m,[a*x,a*y,c*p])>=budget(a,c,p)-1e-9,"profile lower");}
   profileChecks++;
 }
 const a=1,c=.2,eps=.08;
 function root(lo,hi,lower){for(let i=0;i<80;i++){const p=(lo+hi)/2;if((budget(a,c,p)>eps)===lower)lo=p;else hi=p;}return (lo+hi)/2;}
 const pmin=root(0,1,true),pmax=root(1,4,false);
 ok(close(budget(a,c,pmin),eps)&&close(budget(a,c,pmax),eps),"range roots");
 const example={a,c,eps,fullFIS:[-2*c*c-2*Math.abs(c)*Math.sqrt(eps),-2*c*c+2*Math.abs(c)*Math.sqrt(eps)],maskFIS:[-2*c*c*pmax,-2*c*c*pmin],pmin,pmax};
 return {momentChecks,thresholdChecks,profileChecks,matchChecks,cases,example};
}
console.log(JSON.stringify(run(),null,2));

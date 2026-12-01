// Rationale-conditional swap audit; not a reproduction of Peng et al.
// Node 22+. Input: the pinned public FlightPref eval.json.
// https://github.com/jlin816/rewards-from-language/blob/dd6b6d08d179ac5ddd1ad3ab0313df25b8a13d69/rewards/data/eval.json
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
function arithmetic() {
  let settings=0,feasible=0,strictReversals=0,signed=0;
  for(let d=2;d<=7;d++)for(let k=1;k<d;k++)for(let s=1;s<=d-k;s++){
    const n=2*(k+s),v=new Array(d).fill(0);let min=n;
    function rec(i,left){
      if(i===d-1){v[i]=left;if(Math.min(...v.slice(0,k))<Math.max(...v.slice(k)))return;
        feasible++;const m=n-2*v.slice(k,k+s).reduce((a,b)=>a+b,0);
        if(m*(k+s)<n*(k-s))throw Error("bound");min=Math.min(min,m);return;}
      for(let x=0;x<=left;x++){v[i]=x;rec(i+1,left-x);}
    }
    rec(0,n);if(min*(k+s)!==n*(k-s))throw Error("not sharp");settings++;
    if(s>k){const a=s+k,b=2*k;if(!(a>b&&k*a-s*b<0))throw Error("strict witness");strictReversals++;}
  }
  for(let d=1;d<=7;d++)for(let j=0;j<3**d;j++){
    let x=j,c=[];for(let i=0;i<d;i++){c.push(x%3-1);x=Math.floor(x/3);}
    const m=c.reduce((a,b)=>a+b,0);if(m<=0)continue;
    for(let mask=0;mask<2**d;mask++){
      const worst=m-2*c.reduce((a,b,i)=>a+((mask>>i&1)?Math.max(b,0):0),0);
      let exact=Infinity,sub=mask;
      while(true){const y=m-2*c.reduce((a,b,i)=>a+((sub>>i&1)?b:0),0);exact=Math.min(exact,y);if(sub===0)break;sub=(sub-1)&mask;}
      if(exact!==worst)throw Error("worst subset");signed++;
    }
  }
  return {settings,feasible,strictReversals,signed};
}
function audit(games) {
  const groups=[[0],[1,2,3,4],[5,6],[7]],names=["arrival","carrier","stops_and_layover","price"],carriers=["american","delta","jetblue","southwest"];
  const scale=(v,k)=>{if(!Number.isFinite(v)||Math.abs(v*k-Math.round(v*k))>1e-8)throw Error("non-grid value");return Math.round(v*k)};
  const dot=(w,x)=>w.reduce((s,z,i)=>s+z*x[i],0);
  const mk=()=>({pairs:0,anyNegative:0,anyTie:0,anyNonStrict:0,allStrict:0,swaps:0,negative:0,tie:0,strict:0,worstCheck:0,byGroup:[0,0,0,0]});
  const result={games:games.length,rounds:0,utteranceRounds:0,strictPairs:0,ties:0,recordedOptimumViolations:0,topIneligible:0,topNoSwaps:0,top:mk(),topAllNonnegative:mk(),literalMatchedRounds:0,literalPairs:mk(),literalNonpositiveContribution:0,literalNoSwaps:0,examples:[]};
  const evaluate=(bucket,w,x,y,c,keep,tag,gidx,ridx,alt,utt)=>{
    const u=groups.map((g,i)=>i).filter(i=>i!==keep&&groups[i].some(j=>x[j]!==y[j]));if(!u.length)return false;
    const m=dot(w,x)-dot(w,y);
    let anyNeg=false,anyTie=false,min=Infinity,firstNeg=null;
    bucket.pairs++;bucket.byGroup[keep]++;
    for(let mask=1;mask<2**u.length;mask++){
      const a=x.slice(),b=y.slice();let set=[],ss=0;
      for(let j=0;j<u.length;j++)if(mask>>j&1){const i=u[j];set.push(names[i]);ss+=c[i];for(const col of groups[i]){a[col]=y[col];b[col]=x[col];}}
      if(a.slice(1,5).reduce((s,v)=>s+v,0)!==100||b.slice(1,5).reduce((s,v)=>s+v,0)!==100)throw Error("invalid carrier");
      const v=dot(w,a)-dot(w,b);if(v!==m-2*ss)throw Error("formula");
      bucket.swaps++;min=Math.min(min,v);
      if(v<0){bucket.negative++;anyNeg=true;if(firstNeg===null)firstNeg={swap:set,margin:v/200}}
      else if(v===0){bucket.tie++;anyTie=true}else bucket.strict++;
    }
    const predicted=m-2*u.reduce((sum,i)=>sum+Math.max(c[i],0),0);
    if(Math.min(min,m)!==predicted)throw Error("worst formula");
    bucket.worstCheck++;if(anyNeg)bucket.anyNegative++;if(anyTie)bucket.anyTie++;if(anyNeg||anyTie)bucket.anyNonStrict++;else bucket.allStrict++;
    if(firstNeg&&result.examples.filter(e=>e.tag===tag).length<1)result.examples.push({tag,game:gidx,round:ridx,alternative:alt,keep:names[keep],utterance:tag==="literal"?utt:undefined,w:w.map(v=>v/2),x:x.map(v=>v/100),y:y.map(v=>v/100),contributions:c.map(v=>v/200),originalMargin:m/200,...firstNeg});
    return true;
  };
  games.forEach((game,gi)=>{
    const w=game.reward_function.map(v=>scale(v,2));if(w.length!==8)throw Error("weight length");
    game.rounds.forEach((round,ri)=>{
      result.rounds++;if(round.utterance!==null&&round.utterance!==undefined)result.utteranceRounds++;
      const literal=typeof round.utterance==="string"?round.utterance.trim().toLowerCase().match(/^i (?:like|prefer) (american|delta|jetblue|southwest)[.!]?$/):null;
      if(literal)result.literalMatchedRounds++;
      const opts=round.options.map(a=>a.map(v=>scale(v,100)));
      if(opts.some(a=>a.length!==8||a.slice(1,5).some(v=>v!==0&&v!==100)||a.slice(1,5).reduce((s,v)=>s+v,0)!==100))throw Error("invalid features");
      const x=opts[round.optimal_index];if(!x)throw Error("optimal index");
      opts.forEach((y,ai)=>{
        if(ai===round.optimal_index)return;
        const m=dot(w,x)-dot(w,y);if(m<0){result.recordedOptimumViolations++;return;}if(m===0){result.ties++;return;}result.strictPairs++;
        const c=groups.map(g=>g.reduce((s,i)=>s+w[i]*(x[i]-y[i]),0));if(c.reduce((s,v)=>s+v,0)!==m)throw Error("contributions");
        const largest=Math.max(...c.map(Math.abs)),top=c.findIndex(v=>v===largest);
        if(top<0||c.filter(v=>Math.abs(v)===largest).length!==1){result.topIneligible++}
        else {if(!evaluate(result.top,w,x,y,c,top,"oracle",gi,ri,ai))result.topNoSwaps++;
          else if(c.every(v=>v>=0))evaluate(result.topAllNonnegative,w,x,y,c,top,"nonnegative",gi,ri,ai);}
        if(literal){const i=carriers.indexOf(literal[1])+1;if(x[i]===100&&y[i]!==100){
          if(c[1]<=0){result.literalNonpositiveContribution++;return;}
          if(!evaluate(result.literalPairs,w,x,y,c,1,"literal",gi,ri,ai,round.utterance))result.literalNoSwaps++;}}
      });
    });
  });
  return result;
}
const raw=readFileSync(process.argv[2]);
const hash=createHash("sha1").update("blob "+raw.length+"\0").update(raw).digest("hex");
if(hash!=="55ee27598c4ce9eff1bd3565688d283ac3cbf254")throw Error("pinned input blob mismatch: "+hash);
console.log(JSON.stringify({arithmetic:arithmetic(),flightpref:audit(JSON.parse(raw.toString("utf8")))},null,2));

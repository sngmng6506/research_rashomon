// P5 fixed-budget held-out action diagnostic; deterministic assigned reward oracle. Node 22+.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
function run(games) {
 const N=5**8, W=new Int8Array(N*8),G=[[0],[1,2,3,4],[5,6],[7]];
 const check=(v,m)=>{if(!v)throw Error(m)}, dot=(x,y)=>x.reduce((s,v,i)=>s+v*y[i],0), sign=Math.sign;
 const grid=x=>x.map(v=>{const z=Math.round(v*100);check(Math.abs(z-v*100)<1e-8,"feature grid");return z});
 for(let i=0;i<N;i++){let j=i;for(let k=0;k<8;k++){W[i*8+k]=j%5-2;j=Math.floor(j/5)}}
 const evalW=(i,v)=>{let s=0;for(let j=0;j<8;j++)s+=W[i*8+j]*v[j];return s};
 const sub=(x,y)=>x.map((v,i)=>v-y[i]);
 const group=(v,k)=>v.map((x,i)=>G[k].includes(i)?x:0);
 const gcd=(a,b)=>b?gcd(b,a%b):Math.abs(a);
 const key=v=>{let g=v.reduce((s,x)=>gcd(s,x),0);if(!g)return "";let a=v.map(x=>x/g);return (a.find(x=>x!==0)<0?a.map(x=>-x):a).join(",")};
 const rationale=c=>{let k=-1,max=0,ties=0;for(let j=0;j<4;j++){let a=Math.abs(c[j]);if(a>max){max=a;k=j;ties=1}else if(a===max)ties++}return k>=0&&ties===1&&c[k]>0?k+1:0};
 const names=["direct","structured","mixed"];
 const results=Object.fromEntries(names.map(n=>[n,{games:0,rounds:0,cost:0,candidates:0,meanRegret:0,meanAccuracy:0,mmRegret:0,mmAccuracy:0,roundRegret:0,roundCorrect:0,mmRoundRegret:0,mmRoundCorrect:0,trace:[]}]));
 let gamesRun=0,allTruth=0;
 for(let gi=0;gi<games.length;gi+=3){
  const g=games[gi];check(g.rounds.length>=2,"missing holdout");
  const wt=g.reward_function.map(v=>{const x=v*2;check(Number.isInteger(x)&&Math.abs(x)<=2,"reward grid");return x});
  const trueId=wt.reduce((s,x,j)=>s+(x+2)*5**j,0);
  const opts=g.rounds[0].options.map(grid),d=sub(opts[0],opts[1]),y0=sign(dot(wt,d)),v=d.map(x=>x*(y0<0?-1:1));
  const gs=G.map((_,i)=>group(v,i)),diff=gs.map((x,i)=>x.some(Boolean)?i:-1).filter(i=>i>=0);
  const first=Array.from({length:N},(_,i)=>i).filter(i=>sign(evalW(i,d))===y0);
  check(first.includes(trueId),"initial truth");allTruth++;
  const cols=gs.map(h=>Int16Array.from(first,i=>evalW(i,h)));
  const pool=[],seen=new Map();
  function add(vec,lab=null){
    const k=key(vec);if(!k)return -1;if(seen.has(k))return seen.get(k);
    const q=pool.length;seen.set(k,q);pool.push({type:"pair",k,vec,answers:lab??Int8Array.from(first,i=>sign(evalW(i,vec))+1),truth:sign(dot(wt,vec))+1,bins:3});return q;
  }
  for(let i=0;i<opts.length;i++)for(let j=i+1;j<opts.length;j++)add(sub(opts[i],opts[j]));
  for(let m=1;m<3**4;m++){let a=m,s=[];for(let j=0;j<4;j++){s.push(a%3-1);a=Math.floor(a/3)} // m=0 omitted: all -1, same direction as all +1
    const h=v.map((x,i)=>x*s[G.findIndex(gr=>gr.includes(i))]);const k=key(h);if(!k||seen.has(k))continue;
    const labels=new Int8Array(first.length);
    for(let j=0;j<first.length;j++)labels[j]=sign(s[0]*cols[0][j]+s[1]*cols[1][j]+s[2]*cols[2][j]+s[3]*cols[3][j])+1;
    add(h,labels);
  }
  const ra=pool.length;
  if(y0!==0){const labels=Int8Array.from(first,(_,j)=>rationale(cols.map(a=>a[j])));pool.push({type:"rationale",answers:labels,truth:rationale(gs.map(h=>dot(wt,h))),bins:5});}
  const idx=first.indexOf(trueId);for(const q of pool)check(q.answers[idx]===q.truth,"query encoding");
  function pairId(h){const k=key(h);check(seen.has(k),"missing query");return seen.get(k)}
  function policy(name){
   let alive=Int32Array.from(first,(_,i)=>i),cost=1;const used=new Set(),trace=[];
   function ask(qid,force=false){const q=pool[qid];check(!!q&&cost<6,"budget");if(!force&&used.has(qid))throw Error("repeat");used.add(qid);alive=alive.filter(j=>q.answers[j]===q.truth);check(alive.includes(idx),"truth lost");cost++;trace.push(q.type);return q.truth}
   function greedy(mixed){
    let best=-1,score=1e-12;
    for(let qi=0;qi<pool.length;qi++){const q=pool[qi];if(used.has(qi)||(!mixed&&q.type==="rationale"))continue;
     const n=new Int32Array(q.bins);for(let i=0;i<alive.length;i++)n[q.answers[alive[i]]]++;
     let h=0;for(const c of n)if(c){const p=c/alive.length;h-=p*Math.log2(p)}
     if(h>score+1e-12){score=h;best=qi}
    }
    return best;
   }
   if(name==="structured"&&y0!==0){
    const ans=ask(ra);
    if(ans>0){
     const keep=ans-1,pos=[];
     for(const k of diff)if(k!==keep&&cost<6){const q=pairId(gs[k]);const ans=ask(q,true);const direction=pool[q].vec.findIndex(x=>x!==0),same=sign(pool[q].vec[direction])===sign(gs[k][direction]);const s=(ans-1)*(same?1:-1);if(s>0)pos.push(k)}
     if(pos.length&&cost<6){const h=v.map((x,i)=>pos.includes(G.findIndex(gr=>gr.includes(i)))?-x:x);ask(pairId(h),true)}
    }
   }
   while(cost<6){const q=greedy(name==="mixed");if(q<0)break;ask(q)}
   const ids=Int32Array.from(alive,i=>first[i]);check(ids.includes(trueId),"final truth");
   const mu=new Float64Array(8);for(const id of ids)for(let k=0;k<8;k++)mu[k]+=W[id*8+k];for(let k=0;k<8;k++)mu[k]/=ids.length;
   const stats={cost,candidates:ids.length,regret:0,correct:0,mmRegret:0,mmCorrect:0,rounds:0,trace};
   for(const round of g.rounds.slice(1)){
    const options=round.options.map(grid),reward=options.map(x=>dot(wt,x)),max=Math.max(...reward);
    const means=options.map(x=>dot(mu,x)),mp=means.indexOf(Math.max(...means));
    const mm=new Float64Array(options.length);
    for(const id of ids){const vals=options.map(x=>evalW(id,x)),best=Math.max(...vals);for(let j=0;j<vals.length;j++)mm[j]=Math.max(mm[j],best-vals[j])}
    const mi=mm.indexOf(Math.min(...mm)),rg=(max-reward[mp])/200,rm=(max-reward[mi])/200;
    check(rg>=0&&rm>=0,"negative regret");
    stats.regret+=rg;stats.correct+=Number(rg===0);stats.mmRegret+=rm;stats.mmCorrect+=Number(rm===0);stats.rounds++;
   }
   return stats;
  }
  for(const n of names){const s=policy(n),o=results[n];o.games++;o.rounds+=s.rounds;o.cost+=s.cost;o.candidates+=s.candidates;o.meanRegret+=s.regret/s.rounds;o.meanAccuracy+=s.correct/s.rounds;o.mmRegret+=s.mmRegret/s.rounds;o.mmAccuracy+=s.mmCorrect/s.rounds;o.roundRegret+=s.regret;o.roundCorrect+=s.correct;o.mmRoundRegret+=s.mmRegret;o.mmRoundCorrect+=s.mmCorrect;o.trace.push({game:gi,...s})}
  gamesRun++;
 }
 for(const o of Object.values(results)){for(const k of ["meanRegret","meanAccuracy","mmRegret","mmAccuracy","cost","candidates"])o[k]/=o.games}
 const s=results.structured,d=results.direct,m=results.mixed;
 const gate={vsDirect:1-s.meanRegret/d.meanRegret,vsMixed:1-s.meanRegret/m.meanRegret,accuracyOK:s.meanAccuracy>=Math.max(d.meanAccuracy,m.meanAccuracy),minimaxOK:s.mmRegret<=Math.min(d.mmRegret,m.mmRegret)};
 gate.pass=gate.vsDirect>=.1&&gate.vsMixed>=.1&&gate.accuracyOK&&gate.minimaxOK;
 return {grid:N,gamesRun,allTruth,results,gate};
}
const raw=readFileSync(process.argv[2]);
if(createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex')!=='55ee27598c4ce9eff1bd3565688d283ac3cbf254')throw Error('pinned blob mismatch');
console.log(JSON.stringify(run(JSON.parse(raw.toString('utf8'))),null,2));

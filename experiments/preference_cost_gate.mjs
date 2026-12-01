// Locked P3 cost gate; assigned reward oracle, not human labels. Node 22+.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
function audit(train,previous){
 const G=[[0],[1,2,3,4],[5,6],[7]];
 const scale=(v,k)=>{if(!Number.isFinite(v)||Math.abs(v*k-Math.round(v*k))>1e-8)throw Error("non-grid");return Math.round(v*k)};
 const vec=(x,k)=>x.map(v=>scale(v,k));
 const check=(cond,msg)=>{if(!cond)throw Error(msg)};
 const sign=v=>Math.sign(v);
 const dot=(w,x)=>w.reduce((a,b,i)=>a+b*x[i],0);
 const signature=(g,r)=>JSON.stringify([vec(g.reward_function,2),r.options.map(x=>JSON.stringify(vec(x,100))).sort()]);
 const prior=new Set(previous.flatMap(g=>g.rounds.map(r=>signature(g,r))));
 const row=()=>({cost:0,correct:0,wrong:0,positive:0,negative:0,tie:0,directCorrect:0,directExpectedPositive:0});
 const result={trainGames:train.length,previousGames:previous.length,overlapGames:0,rounds:0,strictPairs:0,originalTies:0,originalViolations:0,ineligible:0,noSwaps:0,episodes:0,gamesWithEpisodes:0,anyReversal:0,anyNonStrict:0,swaps:0,negative:0,tie:0,positive:0,unit:row(),bundled:row(),groups:{},gameGains:{win:0,tie:0,loss:0},directWithoutRationaleCorrect:0,checks:0};
 for(const g of train){
  if(g.rounds.some(r=>prior.has(signature(g,r)))){result.overlapGames++;continue}
  const w=vec(g.reward_function,2);let gameN=0,gameB=0,gameC=0;
  for(const r of g.rounds){
   result.rounds++;
   const opts=r.options.map(x=>vec(x,100));check(w.length===8&&opts.every(x=>x.length===8&&x.slice(1,5).every(v=>v===0||v===100)&&x.slice(1,5).reduce((a,b)=>a+b,0)===100),"shape");
   const x=opts[r.optimal_index];check(!!x,"optimal index");
   for(let i=0;i<opts.length;i++){
    if(i===r.optimal_index)continue;const y=opts[i],m=dot(w,x)-dot(w,y);
    if(m<0){result.originalViolations++;continue}if(m===0){result.originalTies++;continue}result.strictPairs++;
    const c=G.map(gr=>gr.reduce((s,j)=>s+w[j]*(x[j]-y[j]),0));
    check(c.reduce((a,b)=>a+b,0)===m,"margin");const max=Math.max(...c.map(Math.abs)),k=c.findIndex(v=>v===max);
    if(k<0||c.filter(v=>Math.abs(v)===max).length!==1){result.ineligible++;continue}
    const u=G.map((_,j)=>j).filter(j=>j!==k&&G[j].some(l=>x[l]!==y[l]));
    if(!u.length){result.noSwaps++;continue}
    gameN++;result.episodes++;
    const pos=u.reduce((mask,j,i)=>mask|(c[j]>0?1<<i:0),0),neg=u.reduce((mask,j,i)=>mask|(c[j]<0?1<<i:0),0);
    const worst=sign(m-2*u.reduce((s,j)=>s+Math.max(c[j],0),0));
    let labels=[],predictions=[],numPos=0,numNeg=0,numTie=0,hit=0,good=0,bad=0,correctNeg=0,correctTie=0;
    const size=2**u.length-1;
    for(let mask=1;mask<=size;mask++){
     let xx=x.slice(),yy=y.slice(),margin=m;
     for(let q=0;q<u.length;q++)if(mask>>q&1){margin-=2*c[u[q]];for(const j of G[u[q]]){xx[j]=y[j];yy[j]=x[j]}}
     check(xx.slice(1,5).reduce((a,b)=>a+b,0)===100&&yy.slice(1,5).reduce((a,b)=>a+b,0)===100,"one-hot");
     check(dot(w,xx)-dot(w,yy)===margin,"direct margin");result.checks++;
     const v=sign(margin);labels.push(v);
     if(v>0)numPos++;else if(v<0)numNeg++;else numTie++;
     let pred=null;
     if((mask&pos)===0||worst>0)pred=1;
     else if((mask&pos)===pos&&(mask&neg)===0)pred=worst;
     if(pred!==null){if(pred!==v)bad++;else {hit++;if(v>0)good++;else if(v<0)correctNeg++;else correctTie++}}
     predictions.push(pred);
    }
    check(Math.min(1,...labels)===worst,"worst label");
    result.checks++;result.swaps+=size;result.negative+=numNeg;result.tie+=numTie;result.positive+=numPos;
    result.anyReversal+=Number(numNeg>0);result.anyNonStrict+=Number(numNeg+numTie>0);
    for(const [key,extra] of [["unit",u.length+Number(pos!==0)],["bundled",1+Number(pos!==0)]]){
     const R=result[key],direct=Math.min(size,extra);
     R.cost+=extra+2;R.correct+=hit;R.wrong+=bad;R.positive+=good;R.negative+=correctNeg;R.tie+=correctTie;R.directCorrect+=direct;R.directExpectedPositive+=direct*numPos/size;
     if(key==="unit"){gameB+=hit;gameC+=direct;result.directWithoutRationaleCorrect+=Math.min(size,extra+1)}
    }
    const key=String(u.length),R=result.groups[key]??(result.groups[key]={episodes:0,swaps:0,negative:0,tie:0,certificate:0,direct:0});R.episodes++;R.swaps+=size;R.negative+=numNeg;R.tie+=numTie;R.certificate+=hit;R.direct+=Math.min(size,u.length+Number(pos!==0));
   }
  }
  if(gameN){result.gamesWithEpisodes++;result.gameGains[gameB>gameC?"win":gameB===gameC?"tie":"loss"]++}
 }
 result.gate={zeroErrors:result.unit.wrong===0,gain:result.unit.correct/result.unit.directCorrect-1,strictReversal:result.anyReversal>0};
 result.gate.pass=result.gate.zeroErrors&&result.gate.gain>=.10&&result.gate.strictReversal;
 return result;
}
const raw=process.argv.slice(2).map(p=>readFileSync(p));
const expected=['53cc2e71d3884f23221f93645906a7777418f5c2','55ee27598c4ce9eff1bd3565688d283ac3cbf254'];
if(raw.length!==2||raw.some((b,i)=>createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')!==expected[i]))throw Error('pinned blob mismatch');
console.log(JSON.stringify(audit(...raw.map(b=>JSON.parse(b.toString('utf8')))),null,2));

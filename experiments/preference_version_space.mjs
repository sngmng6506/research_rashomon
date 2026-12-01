// Exact local additive version-space comparator. Node 22+. No human experiment.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
function compare(train,previous){
 const check=(v,m)=>{if(!v)throw Error(m)};
 const gcd=(a,b)=>b?gcd(b,a%b):Math.abs(a);
 // a[0]+sum(a[i]*x_i) >= 0; strict flag requires >0.
 function feasible(rows,n){
  for(let d=n;d>=0;d--){
   const map=new Map();
   for(let {a,s} of rows){
    check(a.every(Number.isSafeInteger),"unsafe integer");
    if(a.slice(1).every(x=>x===0)){if(a[0]<0||(a[0]===0&&s))return false;continue}
    const g=a.reduce((v,x)=>gcd(v,x),0);a=a.map(x=>x/g);
    const k=a.join(",");if(!map.has(k)||s)map.set(k,{a,s});
   }
   rows=[...map.values()];if(d===0)return true;
   const p=rows.filter(r=>r.a[d]>0),q=rows.filter(r=>r.a[d]<0);
   const next=rows.filter(r=>r.a[d]===0).map(r=>({a:r.a.slice(0,d),s:r.s}));
   for(const u of p)for(const v of q)next.push({a:u.a.slice(0,d).map((x,i)=>-v.a[d]*x+u.a[d]*v.a[i]),s:u.s||v.s});
   rows=next;
  }return true;
 }
 const constraints=(a,s)=>s===0?[{a,s:false},{a:a.map(x=>-x),s:false}]:[{a:a.map(x=>x*s),s:true}];
 function universe(n){
  const z=Array(n).fill(0),base=[{a:[1,...z.map(()=>1)],s:true}];
  const signs=z.map((_,i)=>[0,...z.map((_,j)=>+(i===j))]);
  for(const a of signs)for(const s of [-1,1])base.push({a:[1,...a.slice(1).map(v=>v*s)],s:true});
  const m=2**n-1,forms=[...Array.from({length:m},(_,i)=>[1,...z.map((_,j)=>(i+1)>>j&1?-1:1)]),...signs];
  const patterns=[];
  function dfs(rows,labels){
   if(labels.length===forms.length){patterns.push(labels);return}
   for(const s of [-1,0,1]){const next=rows.concat(constraints(forms[labels.length],s));if(feasible(next,n))dfs(next,[...labels,s]);}
  }
  dfs(base,[]);
  const targets=[...new Map(patterns.map(p=>[p.slice(0,m).join(","),p.slice(0,m)])).values()];
  const common=(P)=>Array.from({length:m},(_,i)=>P.every(p=>p[i]===P[0][i])?P[0][i]:null);
  const count=p=>p.filter(v=>v!==null).length;
  const memo=new Map();
  function policy(ids,b){
   const key=b+":"+ids.join(",");if(memo.has(key))return memo.get(key);
   const P=ids.map(i=>targets[i]),k=count(common(P));let best={worst:k,mean:k,q:-1};
   if(b>0&&k<m){
    for(let j=0;j<m;j++){
     const groups=[-1,0,1].map(s=>ids.filter(i=>targets[i][j]===s)).filter(a=>a.length);
     if(groups.length<2)continue;
     const child=groups.map(g=>policy(g,b-1));
     const score={worst:Math.min(...child.map(c=>c.worst)),mean:child.reduce((s,c,i)=>s+c.mean*groups[i].length,0)/ids.length,q:j};
     if(best.q===-1||score.worst>best.worst||(score.worst===best.worst&&score.mean>best.mean+1e-12))best=score;
    }
   }
   memo.set(key,best);return best;
  }
  function direct(truth,budget){
   let ids=targets.map((_,i)=>i),used=0;
   check(targets.some(p=>p.every((x,i)=>x===truth[i])),"truth absent");
   while(budget>0){const {q}=policy(ids,budget);if(q<0)break;ids=ids.filter(i=>targets[i][q]===truth[q]);budget--;used++}
   return {labels:common(ids.map(i=>targets[i])),used};
  }
  return {patterns,targets,common,direct};
 }
 const U=[null,...[1,2,3].map(universe)];
 const G=[[0],[1,2,3,4],[5,6],[7]],scale=(x,k)=>{check(Math.abs(x*k-Math.round(x*k))<1e-8,"grid");return Math.round(x*k)},vec=(x,k)=>x.map(v=>scale(v,k)),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),sig=(g,r)=>JSON.stringify([vec(g.reward_function,2),r.options.map(x=>JSON.stringify(vec(x,100))).sort()]);
 const prior=new Set(previous.flatMap(g=>g.rounds.map(r=>sig(g,r))));
 const result={universe:U.slice(1).map(x=>({jointPatterns:x.patterns.length,targetPatterns:x.targets.length})),episodes:0,swaps:0,old:0,closure:0,direct:0,directFixed:0,directCost:0,directFixedCost:0,allocated:0,errors:0,extraClosure:0,closureVsDirect:{win:0,tie:0,loss:0},oldVsDirect:{win:0,tie:0,loss:0},byN:{},gameWins:{win:0,tie:0,loss:0},overlapGames:0};
 for(const g of train){
  if(g.rounds.some(r=>prior.has(sig(g,r)))){result.overlapGames++;continue}
  const w=vec(g.reward_function,2);let gb=0,gd=0;
  for(const r of g.rounds){
   const opts=r.options.map(x=>vec(x,100)),x=opts[r.optimal_index];
   for(let j=0;j<opts.length;j++){
    if(j===r.optimal_index)continue;const y=opts[j],M=dot(w,x)-dot(w,y);if(M<=0)continue;
    const c=G.map(gr=>gr.reduce((s,i)=>s+w[i]*(x[i]-y[i]),0)),max=Math.max(...c.map(Math.abs)),k=c.findIndex(v=>v===max);
    if(k<0||c.filter(v=>Math.abs(v)===max).length!==1)continue;
    const u=G.map((_,i)=>i).filter(i=>i!==k&&G[i].some(j=>x[j]!==y[j])),n=u.length;if(!n)continue;
    const m=2**n-1,un=U[n],signs=u.map(i=>Math.sign(c[i])),truth=Array.from({length:m},(_,j)=>Math.sign(M-2*u.reduce((s,i,l)=>s+(((j+1)>>l&1)?c[i]:0),0)));
    const pos=signs.reduce((s,v,i)=>s|(v>0?1<<i:0),0),neg=signs.reduce((s,v,i)=>s|(v<0?1<<i:0),0),worst=pos?truth[pos-1]:1,budget=n+Number(pos!==0);
    const rows=un.patterns.filter(p=>signs.every((v,i)=>p[m+i]===v)&&(!pos||p[pos-1]===worst));
    check(rows.some(p=>truth.every((v,i)=>p[i]===v)),"full truth absent");
    const closure=un.common(rows),old=truth.map((_,i)=>{const a=i+1;return (a&pos)===0||worst>0?1:(a&pos)===pos&&(a&neg)===0?worst:null});
    const direct=un.direct(truth,budget),fixed=un.direct(truth,n+1);
    const valid=p=>p.every((v,i)=>v===null||v===truth[i]);
    check([closure,old,direct.labels,fixed.labels].every(valid),"bad issued label");
    check(old.every((v,i)=>v===null||v===closure[i]),"closure not superset");
    const num=p=>p.filter(v=>v!==null).length,a=num(old),b=num(closure),d=num(direct.labels),f=num(fixed.labels);
    result.episodes++;result.swaps+=m;result.old+=a;result.closure+=b;result.direct+=d;result.directFixed+=f;result.directCost+=direct.used+2;result.directFixedCost+=fixed.used+2;result.allocated+=budget+2;result.extraClosure+=b-a;
    result.closureVsDirect[b>d?"win":b===d?"tie":"loss"]++;result.oldVsDirect[a>d?"win":a===d?"tie":"loss"]++;
    const R=result.byN[n]??(result.byN[n]={episodes:0,old:0,closure:0,direct:0,directFixed:0});R.episodes++;R.old+=a;R.closure+=b;R.direct+=d;R.directFixed+=f;gb+=b;gd+=d;
   }
  }
  result.gameWins[gb>gd?"win":gb===gd?"tie":"loss"]++;
 }
 return result;
}
const raw=process.argv.slice(2).map(p=>readFileSync(p));
const expected=["53cc2e71d3884f23221f93645906a7777418f5c2","55ee27598c4ce9eff1bd3565688d283ac3cbf254"];
if(raw.length!==2||raw.some((b,i)=>createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')!==expected[i]))throw Error('pinned blob mismatch');
console.log(JSON.stringify(compare(...raw.map(b=>JSON.parse(b.toString('utf8')))),null,2));

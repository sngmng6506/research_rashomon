// R4 endpoint transfer diagnostic, NOT human recourse or ElliCE replication. Node 22+.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
function run(raw){
 const check=(p,m)=>{if(!p)throw Error(m)};
 const lines=raw.trim().split(/\r?\n/);check(lines.shift()==="variance,skewness,curtosis,entropy,class","header");
 const rows=lines.map((s,i)=>{let a=s.split(",").map(Number);check(a.length===5&&a.every(Number.isFinite)&&[0,1].includes(a[4]),"row");return {id:i,x:a.slice(0,4),y:a[4]}});
 const n=rows.length;let seed=20261201;
 function rand(){let t=seed=(seed+0x6D2B79F5)|0;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return ((t^t>>>14)>>>0)/4294967296}
 const order=rows.map(r=>r.id);for(let i=n-1;i>0;i--){const j=Math.floor(rand()*(i+1));[order[i],order[j]]=[order[j],order[i]]}
 const nt=Math.floor(.4*n),nv=Math.floor(.2*n),train=order.slice(0,nt),val=order.slice(nt,nt+nv),sel=order.slice(nt+nv,nt+2*nv),test=order.slice(nt+2*nv);
 check(new Set([...train,...val,...sel,...test]).size===n,"split");
 const mean=Array.from({length:4},(_,j)=>train.reduce((s,i)=>s+rows[i].x[j],0)/nt),sd=mean.map((m,j)=>Math.sqrt(train.reduce((s,i)=>s+(rows[i].x[j]-m)**2,0)/nt));check(sd.every(v=>v>0),"sd");
 const X=rows.map(r=>r.x.map((x,j)=>(x-mean[j])/sd[j])),Y=rows.map(r=>r.y);
 const score=(b,x)=>b[0]+b[1]*x[0]+b[2]*x[1]+b[3]*x[2]+b[4]*x[3];
 const predict=(b,i)=>+(score(b,X[i])>=0);
 function fit(ids){let b=[0,0,0,0,0];for(let t=0;t<1000;t++){let g=[0,0,0,0,0];for(const i of ids){const x=X[i],e=1/(1+Math.exp(-score(b,x)))-Y[i];g[0]+=e;for(let j=0;j<4;j++)g[j+1]+=e*x[j]}for(let j=0;j<5;j++)b[j]-=.2*(g[j]/ids.length+(j?.01*b[j]:0));}check(b.every(Number.isFinite),"fit");return b;}
 const models=Array.from({length:31},(_,id)=>{const sample=id===0?train:Array.from({length:nt},()=>train[Math.floor(rand()*nt)]);const b=fit(sample);const err=ids=>ids.reduce((s,i)=>s+(predict(b,i)!==Y[i]),0)/ids.length;return {id,b,valRisk:err(val),testRisk:err(test)}});
 const cap=Math.min(...models.map(m=>m.valRisk))+.02,eligible=models.filter(m=>m.valRisk<=cap+1e-12);
 const ref=models[0].b,donors=train.filter(i=>Y[i]===1&&predict(ref,i)===1).sort((a,b)=>a-b);
 const result={n,splits:{train:train.length,val:val.length,selection:sel.length,test:test.length},models,cap,eligible:eligible.map(m=>m.id),donors:donors.length};
 if(!eligible.includes(models[0])||!donors.length){return {...result,infeasible:"reference cap or donor failure",gate:false}}
 function matrix(ids){const data=[];for(const i of ids){if(predict(ref,i)===1)continue;let best=-1,dist=Infinity;for(const j of donors){const d=X[i].reduce((s,x,k)=>s+(x-X[j][k])**2,0);if(d<dist){dist=d;best=j}}check(best>=0&&predict(ref,best)===1&&Y[best]===1,"endpoint");data.push({id:i,donor:best,accept:eligible.map(m=>predict(m.b,best)).join("")})}return data}
 const selection=matrix(sel),evaluation=matrix(test),M=eligible.length;
 function stats(data){
 const N=data.length;check(N>0,"empty cohort");const counts=eligible.map((_,j)=>data.reduce((s,r)=>s+Number(r.accept[j]),0)),p=data.map(r=>[...r.accept].reduce((s,v)=>s+Number(v),0)/M);
 const mean=counts.reduce((s,c)=>s+c,0)/(M*N);check(Math.abs(mean-p.reduce((s,c)=>s+c,0)/N)<1e-12,"mean identity");
 const mu=mean*N,a=Math.floor(mu+1e-12),r=Math.max(0,mu-a);
 const curve=[1,2,5,10].map(k=>{let best=0;for(let t=1;t<=N;t++)best+=1-(counts.filter(v=>v<t).length/M)**k;best/=N;const indiv=p.reduce((s,v)=>s+1-(1-v)**k,0)/N,lower=(a+1-(1-r)**k)/N;check(best>=lower-1e-12&&best<=indiv+1e-12,"R1 bounds");return {k,single:best,individual:indiv,lower}});
 return {N,counts,mean,variable:p.filter(v=>v>0&&v<1).length,all:p.filter(v=>v===1).length,any:p.filter(v=>v>0).length,max:Math.max(...counts)/N,curve};
 }
 const s=stats(selection),t=stats(evaluation),rank=(i,j)=>eligible[i].valRisk-eligible[j].valRisk||eligible[i].id-eligible[j].id;
 const idx=eligible.map((_,i)=>i),winner=idx.slice().sort((i,j)=>s.counts[j]-s.counts[i]||rank(i,j))[0],risk=idx.slice().sort(rank)[0];
 const gate={eligible:M>=5,cohorts:s.N>=20&&t.N>=20,variable:t.variable/t.N>=.05,gap:t.curve[2].individual-t.curve[2].single>=.05};
 return {...result,selection:s,evaluation:t,selected:{id:eligible[winner].id,selection:s.counts[winner]/s.N,evaluation:t.counts[winner]/t.N},riskMin:{id:eligible[risk].id,selection:s.counts[risk]/s.N,evaluation:t.counts[risk]/t.N},gate:{...gate,pass:Object.values(gate).every(Boolean)},matrix:{selection,evaluation}};
}
const raw=readFileSync(process.argv[2]);
if(createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex')!=='520663c3b413b3f0fd5d1a3b3ae514fef0900c22')throw Error('pinned input mismatch');
console.log(JSON.stringify(run(raw.toString('utf8')),null,2));

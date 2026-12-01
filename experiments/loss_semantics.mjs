// Finite-population loss semantics checks.
function run(){
 const ok=(v,m)=>{if(!v)throw Error(m)};
 const p=[.1875,.0625,.5625,.1875]; // states 00,10,01,11
 const x=[[0,0],[1,0],[0,1],[1,1]];
 const mean=a=>a.reduce((s,v,i)=>s+p[i]*v,0);
 const soft=s=>Math.max(s,0)+Math.log1p(Math.exp(-Math.abs(s)));
 const risk=(m,s)=>mean(s.map((v,i)=>soft(v)-m[i]*v));
 const sw=(m,s,j)=>p.reduce((sum,w,i)=>sum+w*p.reduce((ss,z,k)=>ss+(x[i][1-j]===x[k][1-j]?z/(x[i][1-j]===1?(j===0?.75:.25):(j===0?.25:.75))*(soft(s[k])-m[i]*s[k]):0),0),0);
 let checks=0;const rows=[];
 for(const e of [.02,.01,.005,.001,.0001]){
  const eta=e*e,L=Math.log((1-eta)/eta),m=[eta,eta,eta,1-eta],s=[-L,-L,-L,L];
  const u=x.map(z=>eta+(1-2*eta)*.75*z[0]),v=x.map(z=>eta+(1-2*eta)*.25*z[1]);
  const d=u.map((z,i)=>z-v[i]),C=mean(u.map((z,i)=>z*z-v[i]*v[i])),Q=mean(d.map(z=>z*z));
  const B=2*(C-Math.sqrt(e*Q));ok(B>0,"Brier consensus");
  const a=s.slice(),b=s.slice();a[1]-=e/(p[1]*eta);b[2]-=e/(p[2]*eta);
  const contrast=t=>mean(t.map((z,i)=>z*d[i]));
  const ra=risk(m,a)-risk(m,s),rb=risk(m,b)-risk(m,s);
  for(const t of [s,a,b]){ok(Math.abs(sw(m,t,0)-sw(m,t,1)-contrast(t))<1e-8,"direct switching");checks++;}
  ok(ra>=-1e-12&&ra<=e+1e-12&&rb>=-1e-12&&rb<=e+1e-12,"log risk budget");
  ok(contrast(a)<0&&contrast(b)>0,"both signs");
  ok(a.every((z,i)=>Math.sign(z)===Math.sign(s[i]))&&b.every((z,i)=>Math.sign(z)===Math.sign(s[i])),"same decisions");
  rows.push({epsilon:e,eta,brierMargin:B,logNegative:contrast(a),logPositive:contrast(b),excessA:ra,excessB:rb});
 }
 for(const e of [.1,.01,.001]){const t=Math.log(2/e),m=[0,0,0,1];for(const H of [0,10,100,1000]){
 const a=[-t,-t-H,-t,t],b=[-t,-t,-t-H,t];ok(risk(m,a)<=e&&risk(m,b)<=e,"deterministic risk");ok(Math.abs(sw(m,a,0)-sw(m,a,1)-mean(a.map((v,i)=>v*(.75*x[i][0]-.25*x[i][1]))))<1e-8,"deterministic switching");checks++;
 }}
 return {checks,rows};
}
console.log(JSON.stringify(run(),null,2));

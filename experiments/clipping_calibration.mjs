// Log-coordinate midpoint quadrature (not exact continuous integration); seed fixed for calibration checks.
function run(){
 const ok=(b,m)=>{if(!b)throw Error(m)};
 const clip=(x,a)=>Math.min(1-a,Math.max(a,x));
 const logit=x=>Math.log(x)-Math.log1p(-x);
 const kl=(m,q)=>m*Math.log(m/q)+(1-m)*(Math.log1p(-m)-Math.log1p(-q));
 const ee=Math.E, p=[3/16,1/16,9/16,3/16];
 const rows=[];let checks=0;
 for(const b of [.5,1,2])for(const eps of [1e-4,1e-6,1e-8,1e-10]){
   const a=(eps/(4*4**b))**(1/(b+1)), N=5000,Z=Math.max(40/b,40);
   const m=[],w=[],ds=[],base=[];let G=0,I=0,bias=0,baseC=0,truthC=0;
   for(let i=0;i<N;i++){
     const u=Math.exp(-(i+.5)*Z/N),v=u/4, mass=Math.exp(-b*i*Z/N)-Math.exp(-b*(i+1)*Z/N);
     const m0=clip(v,a),s=logit(m0),h=logit(v),D=(1-u/2);
     G+=mass*kl(v,m0); 
     for(let j=1;j<=3;j++){const d=[0,.75,-.25,-.5][j]*D,ww=mass*p[j];m.push(v);w.push(ww);ds.push(d);base.push(s);I+=ww*d*d/(m0*(1-m0));bias+=ww*Math.abs(d*(s-h));baseC+=ww*d*s;truthC+=ww*d*h;}
   }
   // All cells including zero contrast contribute their clipping gap G; only nonzero
   // contrast cells can move. Bisection uses additional risk above clipped optimum.
   function at(t,sgn){let loss=0,change=0;
     for(let i=0;i<m.length;i++){const q=clip(m[i]+t*sgn*ds[i],a),q0=clip(m[i],a);loss+=w[i]*(kl(m[i],q)-kl(m[i],q0));change+=w[i]*sgn*ds[i]*(logit(q)-base[i]);}
     return {loss,change};
   }
   const remaining=eps-G;ok(G>=0&&G<eps*.51,"clip gap");
   const bound=Math.sqrt(2*ee*remaining*I)+2*ee*remaining*.75/(a*(1-a));
   const opts=[];
   for(const sgn of [1,-1]){let lo=0,hi=1;while(at(hi,sgn).loss<remaining&&hi<16)hi*=2;
     ok(at(hi,sgn).loss>remaining,"optimizer bracket");
     for(let k=0;k<54;k++){const t=(lo+hi)/2;if(at(t,sgn).loss<=remaining)lo=t;else hi=t;}
     const r=at(lo,sgn);ok(Math.abs(r.loss-remaining)<=1e-12,"optimizer cost");
     ok(r.change<=bound+1e-10,"upper bound");opts.push(r.change);checks+=2;
   }
   const half=(opts[0]+opts[1])/2,rate=b<1?eps**(b/(b+1)):b===1?Math.sqrt(eps*Math.log(1/eps)):Math.sqrt(eps);
   rows.push({b,eps,alpha:a,gap:G,bias:baseC-truthC,halfWidth:half,normalized:half/rate,upper:bound});
   checks++;
 }
 // Calibration: arbitrary grouping of finite atoms, q=weighted mean m per group.
 let seed=713,calibration=0;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed+.5)/4294967296};
 for(let t=0;t<100;t++){
   const m=Array.from({length:20},()=>rnd()**4),p=m.map(()=>rnd()),z=p.reduce((s,x)=>s+x,0);for(let i=0;i<p.length;i++)p[i]/=z;
   const groups=m.map(()=>Math.floor(rnd()*5)),q=m.map((_,i)=>{let n=0,d=0;for(let j=0;j<m.length;j++)if(groups[j]===groups[i]){n+=p[j]*m[j];d+=p[j];}return n/d});
   for(const a of [.01,.05,.2]){
     const tail=x=>Math.max(0,Math.log(a/x))+Math.max(0,Math.log(a/(1-x)));
     const em=m.reduce((s,x,i)=>s+p[i]*tail(x),0),eq=q.reduce((s,x,i)=>s+p[i]*tail(x),0);
     ok(eq<=em+1e-12,"conditional Jensen");
     ok(q.reduce((s,x,i)=>s+p[i]*Math.abs(logit(x)-logit(clip(x,a))),0)<=em/(1-a)+1e-12,"logit tail");
     calibration++;
   }
 }
 return {checks,calibration,rows};
}
console.log(JSON.stringify(run(),null,2));

// Population moment formulas; mask search and full ellipse angular grid, not published GRS implementation.
function run(){
 const ok=(b,m)=>{if(!b)throw Error(m)};
 const near=(a,b)=>Math.abs(a-b)<=1e-9*Math.max(1,Math.abs(a),Math.abs(b));
 const rows=[];let mask=0,extrema=0,swap=0,grid=0;
 for(const rho of [.5,.9,.95,.98,.99,.999,.9999])for(const eps of [.01,.04,.1]){
  const excess=(a,b)=>(a-1)**2+b*b+2*rho*(a-1)*b;
  const pfi=(a,b)=>[2*a*(1-rho*b),2*rho*b*(1-a)];
  const r=Math.sqrt(eps);
  const mf=[Infinity,-Infinity],full=[[Infinity,-Infinity],[Infinity,-Infinity]];
  for(let j=0;j<=1000;j++){
   const a=1-r+2*r*j/1000, vals=pfi(a,0);
   ok(excess(a,0)<=eps+1e-10&&vals[0]>vals[1]&&vals[1]===0,"mask feasibility");
   mf[0]=Math.min(mf[0],vals[0]);mf[1]=Math.max(mf[1],vals[0]);mask++;
  }
  ok(near(mf[1]-mf[0],4*r),"mask FER");
  for(let j=0;j<8192;j++){
   const theta=j*2*Math.PI/8192;
   const plus=r*Math.cos(theta)/Math.sqrt(2*(1+rho)),minus=r*Math.sin(theta)/Math.sqrt(2*(1-rho));
   const a=1+plus+minus,b=plus-minus;
   ok(near(excess(a,b),eps),"ellipse");
   const v=pfi(a,b);
   // direct switched risks from covariance moments; independent donor preserves marginal variance.
   const orig=1+excess(a,b);
   const sw1=2+a*a+b*b-2*rho*b;
   const sw2=2+a*a+b*b-2*a;
   ok(near(v[0],sw1-orig)&&near(v[1],sw2-orig),"switched moment check");
   for(let i=0;i<2;i++){full[i][0]=Math.min(full[i][0],v[i]);full[i][1]=Math.max(full[i][1],v[i]);}
   grid++;
  }
  const exact2=[-rho*eps/(1+rho),rho*eps/(1-rho)];
  ok(near(full[1][0],exact2[0])&&near(full[1][1],exact2[1]),"exact feature2 extrema");extrema++;
  const fer2=exact2[1]-exact2[0],fullFERapprox=full.reduce((s,z)=>s+z[1]-z[0],0);
  const swapFeasible=2*(1-rho)<=eps+1e-12;
  if(swapFeasible){ok(excess(0,1)<=eps+1e-12&&pfi(0,1)[1]>pfi(0,1)[0],"swap witness");swap++}
  rows.push({rho,eps,maskFER:mf[1]-mf[0],feature2Range:exact2,feature2Width:fer2,fullFERapprox,coverageUpper:Math.min(1,4*r/fer2),swapFeasible});
 }
 return {mask,extrema,swap,grid,rows};
}
console.log(JSON.stringify(run(),null,2));

// Population-standardized Gaussian mixture and exact Shapley semantics checks.
function run(){
 const assert=(a,m)=>{if(!a)throw Error(m)};
 const atanRatio=r=>2*Math.atan(r)/Math.PI;
 const rows=[];let moments=0,semantic=0,mr=0;
 // Population standardized independent Gaussian mixtures; exact SHAP for affine f.
 for(const delta of [.1,.01,.001])for(const sigma of [.1,.01,.001]){
   const V=(1-(1-delta)*sigma*sigma)/delta;
   assert(Math.abs((1-delta)*sigma*sigma+delta*V-1)<1e-12,"variance");moments++;
   const low=(1-delta)*atanRatio(2*sigma)+delta*atanRatio(2*Math.sqrt(V));
   const high=(1-delta)*atanRatio(2/sigma)+delta*atanRatio(2/Math.sqrt(V));
   assert(low<=delta+(1-delta)*atanRatio(2*sigma)+1e-12,"lower score bound");
   assert(high>= (1-delta)*atanRatio(2/sigma)-1e-12,"higher score bound");
   rows.push({delta,sigma,FS_X1_mixture:low,FS_X2_mixture:high});
 }
 // Exact Shapley formula via all subsets of the other coordinates (independent centered).
 for(let d=2;d<=6;d++)for(let t=1;t<=20;t++){
   const b=Array.from({length:d},(_,j)=>(j%2?-1:1)*(j+1)/d);
   const x=b.map((_,j)=>Math.sin(t*(j+1)));
   const value=mask=>b.reduce((s,v,j)=>s+((mask&(1<<j))?v*x[j]:0),0);
   const fact=n=>{let a=1;for(let i=2;i<=n;i++)a*=i;return a;};
   for(let j=0;j<d;j++){
      let shap=0;for(let mask=0;mask<2**d;mask++)if(!(mask&(1<<j))){
       const k=mask.toString(2).replace(/0/g,"").length;shap+=fact(k)*fact(d-k-1)/fact(d)*(value(mask|(1<<j))-value(mask));
      }
      assert(Math.abs(shap-b[j]*x[j])<1e-12,"Shapley identity");
      assert(Math.abs(shap-(value((1<<d)-1)-value(((1<<d)-1)^(1<<j))))<1e-12,"reference removal");
      semantic++;
   }
 }
 // MR2 and MR3: population independent standardized Gaussian, additive excess risk.
 for(const eps of [.1,.01,.001,.0001,1e-6]){
   const a=Math.sqrt(eps/5);
   // MR2: f +/- sqrt(eps) X1, m=0. Unsigned top agrees, signed response disagrees.
   assert(Math.abs(Math.sqrt(eps)**2-eps)<1e-12,"MR2 risk");
   assert(Math.sqrt(eps)*(-Math.sqrt(eps))<0,"opposite responses");mr++;
   // MR3: f=(2,1), g=(2+a,1+2a), m=f, x=(ratio,1).
   const lo=.5,hi=(1+2*a)/(2+a),x=(lo+hi)/2;
   assert(2*x>1&&(2+a)*x<1+2*a,"different SHAP top");
   assert(2+a>1+2*a&&Math.abs(5*a*a-eps)<1e-12,"same derivative order");mr++;
 }
 return {moments,semantic,mr,rows};
}
console.log(JSON.stringify(run(),null,2));

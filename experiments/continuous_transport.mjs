// Integer loss-law and moment checks, numerical ellipsoid margin checks; no ML benchmark.
function run(){
 const assert=(v,msg)=>{if(!v)throw Error(msg)};
 const probes=[[0,0],[1,0],[-1,0],[0,1],[0,-1],[1,1],[4,3],[-7,11]];
 const points=[];for(const x of [-1,1])for(const z of [-1,1])for(const n of [-1,1])points.push([x,z,5*x+3*z+n]);
 function get(t){
   const joint={};let m1=0,m2=0,mY=0,xy=0,xY=0,zY=0,pfi=[0,0];const D=800;
   for(const [x,z,y] of points){
     const w=100+t*x;const l=probes.map(([a,b])=>(y-a*x-b*z)**2);const key=l.join(",");
     joint[key]=(joint[key]||0)+w;
     m1+=w*x;m2+=w*z;mY+=w*y;xy+=w*x*z;xY+=w*x*y;zY+=w*z*y;
     assert((l[1]+l[2]-2*l[0])/2===x*x,"x square");
     assert((l[3]+l[4]-2*l[0])/2===z*z,"z square");
     assert((l[2]-l[1])/4===x*y,"cross Y");
     assert((l[5]-l[1]-l[3]+l[0])/2===x*z,"cross X");
     const L=(a,b,c)=>(y-a-b*x-c*z)**2;
     assert((L(-1,0,0)-L(1,0,0))/4===y,"affine Y");
     assert((L(1,1,0)-L(1,0,0)-L(0,1,0)+L(0,0,0))/2===x,"affine X");
     for(const [xp,zp,yp] of points){const wp=100+t*xp;
       pfi[0]+=w*wp*((y-5*xp-3*z)**2-(y-5*x-3*z)**2);
       pfi[1]+=w*wp*((y-5*x-3*zp)**2-(y-5*x-3*z)**2);}
   }
   assert(m1===8*t&&m2===0&&mY===5*m1&&xy===0&&xY===5*D&&zY===3*D,"moments");
   assert(pfi[0]===50*(D*D-m1*m1)&&pfi[1]===18*D*D,"PFI");
   return JSON.stringify(Object.entries(joint).sort());
 }
 const base=get(0);let laws=0;
 for(let t=-90;t<=90;t++){assert(get(t)===base,"joint loss law");laws++;}
 let reversals=0;
 for(let k=1;k<=10;k++){
   const h=k/100,eps=h*h/16;
   for(const s of [-1,1]){const t=.8+s*h,v=1-t*t,b=.6;
     const center=2*(v-b*b),rad=2*Math.sqrt(eps)*Math.sqrt(v*v+b*b);
     assert(s===-1?center-rad>0:center+rad<0,"uniform ranking reversal");
   }reversals++;
 }
 return {laws,reversals,observations:8*181};
}
console.log('PASS',run());

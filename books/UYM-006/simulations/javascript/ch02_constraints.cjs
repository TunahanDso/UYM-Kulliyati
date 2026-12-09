// UYM-006 Chapter 02 — ideal geometry only; run with node.
function experiment() {
  const {sin,cos,atan2,PI,hypot,abs,min,max}=Math;
  const L1=.4,L2=.3,O=[.3,.1],R=.06;
  const assert=(v,m)=>{if(!v)throw Error(m)};
  const wrap=x=>atan2(sin(x),cos(x));
  const mobility=(m,N,f)=>m*(N-1-f.length)+f.reduce((a,b)=>a+b,0);
  const norm=v=>hypot(...v);
  const sub=(a,b)=>a.map((v,i)=>v-b[i]);
  const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
  const seg=(o,a,b)=>{const d=sub(b,a),den=dot(d,d);const t=den===0?0:max(0,min(1,dot(sub(o,a),d)/den));return norm(sub(o,a.map((v,i)=>v+t*d[i])))};
  const points=q=>{const [a,b]=q;const p=[L1*cos(a),L1*sin(a)];return [[0,0],p,[p[0]+L2*cos(a+b),p[1]+L2*sin(a+b)]]};
  const clearance=q=>{const [a,b,c]=points(q);return min(seg(O,a,b),seg(O,b,c))-R};
  const path=(a,b,M)=>{assert(Number.isInteger(M)&&M>0,"sample count"); const d=sub(b,a),K=(L1+L2)*abs(d[0])+L2*abs(d[1]);let h=Infinity;for(let i=0;i<=M;i++){h=min(h,clearance(a.map((x,j)=>x+d[j]*i/M)))}return {minimum:h,bound:K/(2*M),state:h<=0?"collision":h>K/(2*M)+1e-12?"clear-in-ideal-model":"unknown"}};
  assert(abs(wrap(-358*PI/180)-2*PI/180)<1e-12,"angle seam");
  assert(mobility(3,3,[1,1])===2&&mobility(3,4,[1,1,1,1])===1&&mobility(6,7,[1,1,1,1,1,1])===6,"mobility");
  assert(seg([1,1],[0,0],[0,0])===hypot(1,1),"degenerate segment");
  assert(abs(seg([2,1],[0,0],[1,0])-hypot(1,1))<1e-12,"clamped endpoint");
  const p=[atan2(.1,.3),0], tcp=norm(sub(points(p)[2],O));assert(abs(clearance(p)+R)<1e-12&&tcp>R,"TCP false negative");
  let seed=6002;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
  let maxClosure=0,maxVelocity=0,maxFD=0;
  const phi=([u,v,w])=>[.3*cos(u)+.5*cos(v)-.3*cos(w)-.5,.3*sin(u)+.5*sin(v)-.3*sin(w)];
  const A=([u,v,w])=>[[-.3*sin(u),-.5*sin(v),.3*sin(w)],[.3*cos(u),.5*cos(v),-.3*cos(w)]];
  for(let i=0;i<1000;i++){
    const u=(2*rand()-1)*PI,q=[u,0,u],j=A(q);
    maxClosure=max(maxClosure,norm(phi(q)));
    maxVelocity=max(maxVelocity,norm(j.map(row=>dot(row,[.2,0,.2]))));
    for(let k=0;k<3;k++){const plus=q.slice(),minus=q.slice(),h=1e-6;plus[k]+=h;minus[k]-=h;const fp=phi(plus),fm=phi(minus);for(let row=0;row<2;row++)maxFD=max(maxFD,abs((fp[row]-fm[row])/(2*h)-j[row][k]))}
  }
  assert(maxClosure<1e-12&&maxVelocity<1e-12&&maxFD<1e-8,"four-bar");
  const det=(j,i,k)=>j[0][i]*j[1][k]-j[0][k]*j[1][i];
  assert(abs(det(A([PI/3,0,PI/3]),1,2)+.15*sin(PI/3))<1e-12,"input determinant");
  assert([det(A([0,0,0]),0,1),det(A([0,0,0]),0,2),det(A([0,0,0]),1,2)].every(x=>abs(x)<1e-12),"rank drop");
  let q=[0,0,0];q[2]+=PI/2;q[0]+=.2*cos(q[2]);q[1]+=.2*sin(q[2]);q[2]-=PI/2;assert(norm(sub(q,[0,.2,0]))<1e-12,"unicycle");
  const clear=path([-1,0],[-.5,.2],32),collision=path([-.3,0],[.8,0],64),unknown=path([-.3,0],[.8,0],1);
  assert(clear.state==="clear-in-ideal-model"&&collision.state==="collision"&&unknown.state==="unknown","path classification");
  let maxLipschitzExcess=0;
  for(let i=0;i<1000;i++){const a=[(2*rand()-1)*PI,(2*rand()-1)*PI],b=[(2*rand()-1)*PI,(2*rand()-1)*PI],d=sub(b,a);const K=.7*abs(d[0])+.3*abs(d[1]);maxLipschitzExcess=max(maxLipschitzExcess,abs(clearance(b)-clearance(a))-K)}
  assert(maxLipschitzExcess<1e-12,"Lipschitz check");
  const rows=["q1_deg,q2_deg,clearance_m,collision"];
  for(let a=-180;a<=180;a+=5)for(let b=-180;b<=180;b+=5){const h=clearance([a*PI/180,b*PI/180]);rows.push([a,b,h.toFixed(12),h<=0?1:0].join(","))}
  return {report:{status:"PASS",fourbarCases:1000,lipschitzCases:1000,maxClosure,maxVelocity,maxFD,maxLipschitzExcess,tcp,linkClearance:clearance(p),clear,collision,unknown,csvRows:rows.length-1},csv:rows.join("\n")+"\n"};
}
const {report,csv}=experiment();
console.log(JSON.stringify(report,null,2));
const fs=require("node:fs"), path=require("node:path");
const target=path.join(__dirname,"../data/ch02_cspace.csv");
fs.mkdirSync(path.dirname(target),{recursive:true});
fs.writeFileSync(target,csv);

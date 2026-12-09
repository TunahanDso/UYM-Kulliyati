// UYM-006 ch03: deterministic ideal geometry regression.
function experiment(){
const {sin,cos,sqrt,atan2,acos,abs,hypot,PI}=Math;
const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
const I=[[1,0,0],[0,1,0],[0,0,1]], zero=[0,0,0];
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),scale=(a,s)=>a.map(x=>x*s),norm=a=>hypot(...a),unit=a=>{const n=norm(a);if(!Number.isFinite(n)||n<1e-15)throw Error("invalid norm");return scale(a,1/n)};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const tr=A=>A[0].map((_,i)=>A.map(r=>r[i])),mv=(A,v)=>A.map(r=>dot(r,v)),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))),err=(A,B)=>Math.max(...A.flatMap((r,i)=>r.map((x,j)=>abs(x-B[i][j])))),ve=(a,b)=>norm(sub(a,b));
const det=A=>dot(A[0],cross(A[1],A[2]));
const valid=A=>A.length===3&&A.every(r=>r.length===3&&r.every(Number.isFinite))&&err(mm(tr(A),A),I)<1e-10&&abs(det(A)-1)<1e-10;
const rx=a=>[[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]],ry=a=>[[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]],rz=a=>[[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]];
const euler=(y,p,r)=>mm(mm(rz(y),ry(p)),rx(r));
const eulerBack=R=>{assert(valid(R),"invalid rotation");const c=hypot(R[0][0],R[1][0]);if(c<1e-10)return null;return [atan2(R[1][0],R[0][0]),atan2(-R[2][0],c),atan2(R[2][1],R[2][2])]};
const axisR=(n,a)=>{n=unit(n);return I.map((row,i)=>row.map((_,j)=>{const v=I[j],z=add(add(scale(n,dot(n,v)),scale(sub(v,scale(n,dot(n,v))),cos(a))),scale(cross(n,v),sin(a)));return z[i]}))};
const axisQ=(n,a)=>[cos(a/2),...scale(unit(n),sin(a/2))];
const mulQ=(a,b)=>{const u=a.slice(1),v=b.slice(1);return [a[0]*b[0]-dot(u,v),...add(add(scale(v,a[0]),scale(u,b[0])),cross(u,v))]};
const qR=q=>{q=unit(q);const [w,x,y,z]=q;return [[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]]};
function RQ(R){assert(valid(R),"invalid rotation");const [a,b,c]=R, candidates=[1+a[0]+b[1]+c[2],1+a[0]-b[1]-c[2],1-a[0]+b[1]-c[2],1-a[0]-b[1]+c[2]];const k=candidates.indexOf(Math.max(...candidates)),v=sqrt(Math.max(0,candidates[k]))/2,d=4*v;return unit(k===0?[v,(c[1]-b[2])/d,(a[2]-c[0])/d,(b[0]-a[1])/d]:k===1?[(c[1]-b[2])/d,v,(a[1]+b[0])/d,(a[2]+c[0])/d]:k===2?[(a[2]-c[0])/d,(a[1]+b[0])/d,v,(b[2]+c[1])/d]:[(b[0]-a[1])/d,(a[2]+c[0])/d,(b[2]+c[1])/d,v])}
const slerp=(a,b,t)=>{a=unit(a);b=unit(b);let d=dot(a,b);if(d<0){b=scale(b,-1);d=-d}d=Math.min(1,Math.max(-1,d));if(d>1-1e-10)return unit(add(scale(a,1-t),scale(b,t)));const h=acos(d);return unit(add(scale(a,sin((1-t)*h)/sin(h)),scale(b,sin(t*h)/sin(h))))};
const T=(R,t=zero)=>({R,t}),compose=(A,B)=>T(mm(A.R,B.R),add(mv(A.R,B.t),A.t)),inv=A=>T(tr(A.R),scale(mv(tr(A.R),A.t),-1)),apply=(A,p)=>add(mv(A.R,p),A.t);
const chain=(...ts)=>ts.reduce(compose,T(I));
const ex=[1,0,0],ey=[0,1,0],ez=[0,0,1];
assert(ve(mv(mm(rz(PI/2),rx(PI/2)),ex),ey)<1e-12,"order 1");
assert(ve(mv(mm(rx(PI/2),rz(PI/2)),ex),ez)<1e-12,"order 2");
assert(ve(mv(tr(rz(PI/2)),ex),scale(ey,-1))<1e-12,"passive");
assert(!valid([[1,0,0],[0,1,0],[0,0,-1]]),"reflection");
assert(err(euler(.4,PI/2,.7),euler(1.4,PI/2,1.7))<1e-12&&eulerBack(euler(.4,PI/2,.7))===null,"gimbal lock");
for(const n of [ex,ey,ez,[1,1,1]])for(const a of [0,1e-12,PI-1e-12,PI])assert(err(qR(RQ(axisR(n,a))),axisR(n,a))<1e-12,"axis endpoint");
let rejected=0;for(const bad of [[0,0,0,0],[NaN,0,0,0]]){try{qR(bad)}catch(e){rejected++}}assert(rejected===2,"bad quaternion");
const camera=apply(chain(T(rz(PI/2),[.4,.2,.1]),T(I,[.05,0,.1])),[.1,.02,.3]);assert(ve(camera,[.38,.35,.5])<1e-12,"camera");
const q90=axisQ(ez,PI/2),q0=[1,0,0,0];assert(err(qR(slerp(q0,q90,.5)),rz(PI/4))<1e-12,"slerp half");
assert(err(qR(slerp(q0,scale(q90,-1),.5)),rz(PI/4))<1e-12,"slerp sign");
assert(err(qR(slerp(q0,scale(q0,-1),.5)),I)<1e-12,"antipodal");
let seed=6003;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},v=()=>Array.from({length:3},()=>2*rnd()-1),ang=()=>PI*(2*rnd()-1);
const mx={orthogonality:0,determinant:0,vectorNorm:0,rodriguesQuaternion:0,matrixRoundtrip:0,quaternionComposition:0,transformRoundtrip:0,transformComposition:0,planar2R:0,eulerRoundtrip:0,slerpNorm:0,slerpEndpoint:0};
const record=(k,e)=>mx[k]=Math.max(mx[k],e);
for(let i=0;i<1500;i++){
const n=v(),a=ang(),q=axisQ(n,a),R=axisR(n,a),S=euler(ang(),ang()/2*.99,ang()),p=v(),q2=axisQ(v(),ang());
record("orthogonality",err(mm(tr(R),R),I));record("determinant",abs(det(R)-1));record("vectorNorm",abs(norm(mv(R,p))-norm(p)));
record("rodriguesQuaternion",err(R,qR(q)));record("matrixRoundtrip",err(R,qR(RQ(R))));record("quaternionComposition",err(qR(mulQ(q,q2)),mm(qR(q),qR(q2))));
const A=T(R,v()),B=T(S,v());record("transformRoundtrip",ve(apply(inv(A),apply(A,p)),p));record("transformComposition",ve(apply(compose(A,B),p),apply(A,apply(B,p))));
const x=ang(),y=ang(),F=chain(T(rz(x)),T(I,[.4,0,0]),T(rz(y)),T(I,[.3,0,0]));record("planar2R",ve(F.t,[.4*cos(x)+.3*cos(x+y),.4*sin(x)+.3*sin(x+y),0]));
record("eulerRoundtrip",err(euler(...eulerBack(S)),S));record("slerpNorm",abs(norm(slerp(q,q2,rnd()))-1));record("slerpEndpoint",Math.max(err(qR(slerp(q,q2,0)),qR(q)),err(qR(slerp(q,q2,1)),qR(q2))));
}
for(const [k,e] of Object.entries(mx))assert(e<1e-10,k+" failed: "+e);
const rows=["pitch_deg,condition"];for(let i=0;i<=179;i++){const d=i*.5,s=sin(d*PI/180);rows.push([d,sqrt((1+s)/(1-s))].join(","))}for(const d of [89.9,89.99]){const s=sin(d*PI/180);rows.push([d,sqrt((1+s)/(1-s))].join(","))}
return {report:{status:"PASS",randomCases:1500,metrics:mx,camera,calibrationErrorMm:500*.5*PI/180,timeBoundMm:14,conditioningRows:rows.length-1},csv:rows.join("\n")+"\n"};
}
const {report,csv}=experiment();
console.log(JSON.stringify(report,null,2));
const fs=require('node:fs'),path=require('node:path');
const dest=path.join(__dirname,'../data/ch03_euler_condition.csv');
fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,csv);

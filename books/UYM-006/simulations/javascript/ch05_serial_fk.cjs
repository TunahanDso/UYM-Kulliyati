// UYM-006 ch05: deterministic serial-chain regression.
function experiment(){
const {sin,cos,PI,hypot,abs}=Math;
const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
const I=[[1,0,0],[0,1,0],[0,0,1]],zero=[0,0,0];
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),norm=v=>hypot(...v);
const tr=A=>A[0].map((_,i)=>A.map(r=>r[i])),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))),mv=(A,v)=>A.map(r=>dot(r,v)),me=(A,B)=>Math.max(...A.flatMap((r,i)=>sub(r,B[i]).map(abs))),ve=(a,b)=>norm(sub(a,b));
const Rx=a=>[[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]],Ry=a=>[[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]],Rz=a=>[[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]];
const T=(R=I,p=zero)=>({R,p}),mul=(A,B)=>T(mm(A.R,B.R),add(mv(A.R,B.p),A.p)),inv=A=>T(tr(A.R),mv(tr(A.R),A.p).map(x=>-x)),apply=(A,p)=>add(mv(A.R,p),A.p);
const te=(A,B)=>Math.max(me(A.R,B.R),ve(A.p,B.p));
const X=l=>T(I,[l,0,0]),Z=l=>T(I,[0,0,l]),Y=l=>T(I,[0,l,0]);
const axisR=(a,q)=>{const [x,y,z]=a,c=cos(q),s=sin(q),d=1-c;return [[c+x*x*d,x*y*d-z*s,x*z*d+y*s],[y*x*d+z*s,c+y*y*d,y*z*d-x*s],[z*x*d-y*s,z*y*d+x*s,c+z*z*d]]};
const joint=(axis,type,P=T(),C=T())=>({axis,type,P,C});
const ex=[1,0,0],ey=[0,1,0],ez=[0,0,1];
function fk(joints,q,B=T(),H=T()){
 assert(q.length===joints.length,"joint count");const frames=[B];let g=B;
 for(let i=0;i<joints.length;i++){const {axis,type,P,C}=joints[i];assert(axis.length===3&&axis.every(Number.isFinite)&&abs(norm(axis)-1)<1e-12,"unit axis");assert(Number.isFinite(q[i]),"nonfinite coordinate");assert(type==="R"||type==="P","joint type");const U=type==="R"?T(axisR(axis,q[i])):T(I,axis.map(x=>x*q[i]));g=mul(mul(mul(g,P),U),C);frames.push(g)}
 return {frames,tcp:mul(g,H)}
}
const planar=l=>l.map(x=>joint(ez,"R",T(),X(x)));
const ppp=[joint(ex,"P"),joint(ey,"P"),joint(ez,"P")];
const scara=[joint(ez,"R",Z(.5),X(.4)),joint(ez,"R",T(),X(.3)),joint([0,0,-1],"P"),joint(ez,"R")];
const six=[joint(ez,"R",Z(.25)),joint(ey,"R",T(),X(.4)),joint(ey,"R",T(),X(.3)),joint(ex,"R"),joint(ey,"R"),joint(ex,"R",T(),X(.1))];
function analyticPlanar(q,l){let a=0,x=0,y=0;const f=[T()];for(let i=0;i<q.length;i++){a+=q[i];x+=l[i]*cos(a);y+=l[i]*sin(a);f.push(T(Rz(a),[x,y,0]))}return f}
function analyticSix(q){const [u,v,w,a,b,c]=q;const r=.4*cos(v)+.3*cos(v+w),z=.25-.4*sin(v)-.3*sin(v+w),pw=[r*cos(u),r*sin(u),z];const R=mm(mm(mm(mm(Rz(u),Ry(v+w)),Rx(a)),Ry(b)),Rx(c));return {pw,tcp:T(R,add(pw,R.map(row=>.1*row[0])))}}
const refs=[
 [fk(planar([.4,.3,.15]),[0,PI/2,-PI/2]).tcp,T(I,[.55,.3,0])],
 [fk(scara,[0,PI/2,.12,-PI/2]).tcp,T(I,[.4,.3,.38])],
 [fk(six,[0,0,0,0,0,0]).tcp,T(I,[.8,0,.25])],
 [fk(six,[PI/2,0,0,0,0,0]).tcp,T(Rz(PI/2),[0,.8,.25])],
 [fk(six,[0,PI/2,0,0,0,0]).tcp,T(Ry(PI/2),[0,0,-.55])],
 [fk(planar([.4,.3]),[0,PI/2],T(),X(.05)).tcp,T(Rz(PI/2),[.4,.35,0])]
];
for(const [a,b] of refs)assert(te(a,b)<1e-12,"fixed reference");
let rejected=0;for(const [j,q] of [[planar([.4]),[]],[planar([.4]),[NaN]],[[joint([2,0,0],"R")],[0]],[[joint(ex,"bad")],[0]]]){try{fk(j,q)}catch(e){rejected++}}assert(rejected===4,"bad input");
let seed=6005;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},ang=()=>PI*(2*rand()-1),v=()=>Array.from({length:3},()=>2*rand()-1);
const mx={planar2R:0,planar3R:0,intermediateFrames:0,cartesianPPP:0,scara:0,sixR:0,wristCenter:0,baseToolComposition:0,toolInverse:0,lengthSensitivity:0};
const rec=(k,e)=>mx[k]=Math.max(mx[k],e);
for(let i=0;i<2000;i++){
const q=[ang(),ang(),ang()], l=[.4,.3,.15],f3=fk(planar(l),q),a3=analyticPlanar(q,l),f2=fk(planar(l.slice(0,2)),q.slice(0,2));
rec("planar2R",te(f2.tcp,a3[2]));rec("planar3R",te(f3.tcp,a3[3]));rec("intermediateFrames",Math.max(...f3.frames.map((f,j)=>te(f,a3[j]))));
const d=v();rec("cartesianPPP",te(fk(ppp,d).tcp,T(I,d)));
const s=[ang(),ang(),.2*rand(),ang()],a=s[0]+s[1];rec("scara",te(fk(scara,s).tcp,T(Rz(a+s[3]),[.4*cos(s[0])+.3*cos(a),.4*sin(s[0])+.3*sin(a),.5-s[2]])));
const q6=Array.from({length:6},ang),f6=fk(six,q6),a6=analyticSix(q6);rec("sixR",te(f6.tcp,a6.tcp));rec("wristCenter",Math.max(...f6.frames.slice(3,6).map(f=>ve(f.p,a6.pw))));
const B=T(mm(Rz(ang()),Ry(ang())),v()),H=T(Rx(ang()),v()),world=fk(six,q6,B,H).tcp;
rec("baseToolComposition",te(world,T(mm(mm(B.R,a6.tcp.R),H.R),add(B.p,mv(B.R,add(a6.tcp.p,mv(a6.tcp.R,H.p)))))));
rec("toolInverse",te(mul(world,inv(H)),fk(six,q6,B).tcp));
const dl=[.002*(rand()-.5),.002*(rand()-.5)],p0=f2.tcp.p,p1=fk(planar([l[0]+dl[0],l[1]+dl[1]]),q.slice(0,2)).tcp.p;
rec("lengthSensitivity",ve(sub(p1,p0),[dl[0]*cos(q[0])+dl[1]*cos(q[0]+q[1]),dl[0]*sin(q[0])+dl[1]*sin(q[0]+q[1]),0]));
}
for(const [k,e] of Object.entries(mx))assert(e<1e-10,k+" "+e);
const motorAngle=5*2*PI,ratio=50;assert(abs(motorAngle/ratio-PI/5)<1e-12,"motor reduction");assert(abs(.005*motorAngle/(2*PI*ratio)-.0005)<1e-12,"screw lead");
const rows=["q1_deg,q2_deg,x_m,y_m,r_m"];let rmin=Infinity,rmax=0;for(let a=-180;a<=180;a+=10)for(let b=-180;b<=180;b+=10){const p=fk(planar([.4,.3]),[a*PI/180,b*PI/180]).tcp.p,r=hypot(p[0],p[1]);rmin=Math.min(rmin,r);rmax=Math.max(rmax,r);rows.push([a,b,p[0],p[1],r].join(","))}
assert(abs(rmin-.1)<1e-12&&abs(rmax-.7)<1e-12,"radial boundaries");
return {report:{status:"PASS",randomCases:2000,metrics:mx,fixedReferenceCases:refs.length,rejectedInputCases:rejected,workspaceRows:rows.length-1,rmin,rmax,toolOffsetErrorMm:50*Math.SQRT2},csv:rows.join("\n")+"\n"};
}
const {report,csv}=experiment();
console.log(JSON.stringify(report,null,2));
const fs=require('node:fs'),path=require('node:path');
const dest=path.join(__dirname,'../data/ch05_workspace.csv');
fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,csv);

// UYM-006 ch06: deterministic DH/MDH/PoE cross-model regression.
function experiment(){
const {sin,cos,PI,hypot,abs,atan2}=Math;
const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
const I=[[1,0,0],[0,1,0],[0,0,1]],zero=[0,0,0],ex=[1,0,0],ey=[0,1,0],ez=[0,0,1];
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),sc=(a,k)=>a.map(x=>x*k),norm=a=>hypot(...a);
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const tr=A=>A[0].map((_,i)=>A.map(r=>r[i])),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))),mv=(A,v)=>A.map(r=>dot(r,v)),me=(A,B)=>Math.max(...A.flatMap((r,i)=>sub(r,B[i]).map(abs))),ve=(a,b)=>norm(sub(a,b));
const rx=a=>[[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]],ry=a=>[[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]],rz=a=>[[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]];
const T=(R=I,p=zero)=>({R,p}),mul=(A,B)=>T(mm(A.R,B.R),add(mv(A.R,B.p),A.p)),inv=A=>T(tr(A.R),sc(mv(tr(A.R),A.p),-1)),chain=(...xs)=>xs.reduce(mul,T());
const X=a=>T(I,[a,0,0]),Z=d=>T(I,[0,0,d]),RX=a=>T(rx(a)),RY=a=>T(ry(a)),RZ=a=>T(rz(a));
const row=(theta,d,a,alpha,type="R",sign=1)=>({theta,d,a,alpha,type,sign});
function params(r,q){assert(Number.isFinite(q)&&[r.theta,r.d,r.a,r.alpha].every(Number.isFinite)&&(r.type==="R"||r.type==="P")&&[1,-1].includes(r.sign),"invalid DH row");return [r.theta+(r.type==="R"?r.sign*q:0),r.d+(r.type==="P"?r.sign*q:0)]}
function dh(r,q){const [t,d]=params(r,q),c=cos(t),s=sin(t),ca=cos(r.alpha),sa=sin(r.alpha);return T([[c,-s*ca,s*sa],[s,c*ca,-c*sa],[0,sa,ca]],[r.a*c,r.a*s,d])}
function mdh(r,q,a,alpha){const [t,d]=params(r,q),c=cos(t),s=sin(t),ca=cos(alpha),sa=sin(alpha);return T([[c,-s,0],[ca*s,ca*c,-sa],[sa*s,sa*c,ca]],[a,-d*sa,d*ca])}
const classic=(rows,q,H=T())=>chain(...rows.map((r,i)=>dh(r,q[i])),H);
const modified=(rows,q,H=T())=>chain(...rows.map((r,i)=>mdh(r,q[i],i?rows[i-1].a:0,i?rows[i-1].alpha:0)),X(rows.at(-1).a),RX(rows.at(-1).alpha),H);
const wrong=(rows,q,H=T())=>chain(...rows.map((r,i)=>mdh(r,q[i],r.a,r.alpha)),H);
const screw=(w,p)=>[...w,...sc(cross(w,p),-1)],prism=w=>[0,0,0,...w];
function derive(rows,H=T()){let G=T();const S=[];for(const r of rows){const axis=sc(mv(G.R,ez),r.sign);S.push(r.type==="R"?screw(axis,G.p):prism(axis));G=mul(G,dh(r,0))}return {S,M:mul(G,H)}}
function exp(S,q){const w=S.slice(0,3),v=S.slice(3);if(norm(w)<1e-14)return T(I,sc(v,q));const [x,y,z]=w,c=cos(q),s=sin(q),d=1-c;const R=[[c+x*x*d,x*y*d-z*s,x*z*d+y*s],[y*x*d+z*s,c+y*y*d,y*z*d-x*s],[z*x*d-y*s,z*y*d+x*s,c+z*z*d]];const wv=cross(w,v);return T(R,add(sub(wv,mv(R,wv)),sc(w,dot(w,v)*q)))}
const adj=(A,S)=>{const w=mv(A.R,S.slice(0,3));return [...w,...add(mv(A.R,S.slice(3)),cross(A.p,w))]};
const poe=(S,M,q)=>chain(...S.map((s,i)=>exp(s,q[i])),M);
const body=(S,M,q)=>chain(M,...S.map((s,i)=>exp(adj(inv(M),s),q[i])));
const L=.4,b=.3,h=.25,c=.1,H=RY(-PI/2);
const rows2=[row(0,0,L,0),row(0,0,b,0)],rows4=[row(0,.5,L,0),row(0,0,b,0),row(0,0,0,0,"P",-1),row(0,0,0,0)];
const rows6=[row(0,h,0,-PI/2),row(0,0,L,0),row(PI/2,0,0,PI/2),row(0,b,0,-PI/2),row(0,0,0,PI/2),row(0,c,0,0)];
const models=[
{rows:rows2,H:T(),S:[screw(ez,zero),screw(ez,[L,0,0])],M:X(L+b),reference:q=>chain(RZ(q[0]),X(L),RZ(q[1]),X(b))},
{rows:rows4,H:T(),S:[screw(ez,zero),screw(ez,[L,0,.5]),prism([0,0,-1]),screw(ez,[L+b,0,.5])],M:T(I,[L+b,0,.5]),reference:q=>chain(Z(.5),RZ(q[0]),X(L),RZ(q[1]),X(b),Z(-q[2]),RZ(q[3]))},
{rows:rows6,H,S:[screw(ez,zero),screw(ey,[0,0,h]),screw(ey,[L,0,h]),screw(ex,[L+b,0,h]),screw(ey,[L+b,0,h]),screw(ex,[L+b,0,h])],M:T(I,[L+b+c,0,h]),reference:q=>chain(Z(h),RZ(q[0]),RY(q[1]),X(L),RY(q[2]),X(b),RX(q[3]),RY(q[4]),RX(q[5]),X(c))}
];
const metrics={classicPosition:0,classicRotation:0,modifiedPosition:0,modifiedRotation:0,spacePosition:0,spaceRotation:0,bodyPosition:0,bodyRotation:0,derivedPosition:0,derivedRotation:0,homeScrew:0,homePose:0,commonNormal:0};
const rec=(k,x)=>metrics[k]=Math.max(metrics[k],x);
for(const m of models){m.derived=derive(m.rows,m.H);rec("homePose",Math.max(ve(m.M.p,m.derived.M.p),me(m.M.R,m.derived.M.R)));for(let i=0;i<m.S.length;i++)rec("homeScrew",ve(m.S[i],m.derived.S[i]))}
let seed=6006;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},ang=()=>PI*(2*rnd()-1);
for(let k=0;k<2000;k++){
for(const m of models){const q=m.rows.map(r=>r.type==="P"?.2*rnd():ang()),ref=m.reference(q);for(const [name,P] of [["classic",classic(m.rows,q,m.H)],["modified",modified(m.rows,q,m.H)],["space",poe(m.S,m.M,q)],["body",body(m.S,m.M,q)],["derived",poe(m.derived.S,m.derived.M,q)]]){rec(name+"Position",ve(P.p,ref.p));rec(name+"Rotation",me(P.R,ref.R))}}
const u=ex,v=[cos(.3+2*rnd()),sin(.3+2*rnd()),0];const t=.3+2*rnd(),vv=[cos(t),sin(t),0],r=[rnd(),rnd(),rnd()],cuv=dot(u,vv),den=1-cuv*cuv,b1=dot(u,r),b2=-dot(vv,r),la=(b1+cuv*b2)/den,mu=(cuv*b1+b2)/den,w=add(r,sub(sc(vv,mu),sc(u,la)));rec("commonNormal",Math.max(abs(dot(w,u)),abs(dot(w,vv))));
}
for(const [k,v] of Object.entries(metrics))assert(v<1e-10,k+" "+v);
const angleError=(A,B)=>{const R=mm(tr(A),B),s=.5*hypot(R[2][1]-R[1][2],R[0][2]-R[2][0],R[1][0]-R[0][1]),c=(R[0][0]+R[1][1]+R[2][2]-1)/2;return atan2(s,c)};
const home=classic(rows6,[0,0,0,0,0,0]),missingToolDeg=angleError(home.R,I)*180/PI;assert(abs(missingToolDeg-90)<1e-10,"tool correction");
const scaraSignError=ve(classic(rows4,[0,0,.12,0]).p,classic(rows4.map((r,i)=>i===2?{...r,sign:1}:r),[0,0,.12,0]).p)*1000;assert(abs(scaraSignError-240)<1e-10,"prismatic sign");
const rows=["q2_deg,wrong_mdh_mm,correct_mm,wrong_mdh_orientation_deg"];let maxWrong=0,minWrong=Infinity,maxWrongAngle=0;
for(let deg=-180;deg<=180;deg+=2){const q=[.35,deg*PI/180,-.4,.6,.7,-.3],ref=models[2].reference(q),bad=wrong(rows6,q,H),good=modified(rows6,q,H),e=ve(bad.p,ref.p)*1000,a=angleError(bad.R,ref.R)*180/PI;maxWrong=Math.max(maxWrong,e);minWrong=Math.min(minWrong,e);maxWrongAngle=Math.max(maxWrongAngle,a);rows.push([deg,e,ve(good.p,ref.p)*1000,a].join(","))}
assert(maxWrong>100,"negative control");
const missingMdhEndMm=ve(chain(mdh(rows2[0],0,0,0),mdh(rows2[1],0,L,0)).p,[L+b,0,0])*1000;assert(abs(missingMdhEndMm-300)<1e-10,"mdh tool");
return {report:{status:"PASS",randomSets:2000,modelConfigurations:6000,metrics,negativeControls:{missingToolDeg,scaraSignErrorMm:scaraSignError,missingMdhEndMm,wrongMdhMinMm:minWrong,wrongMdhMaxMm:maxWrong,wrongMdhMaxOrientationDeg:maxWrongAngle},csvRows:rows.length-1},csv:rows.join("\n")+"\n"};
}
const {report,csv}=experiment();
console.log(JSON.stringify(report,null,2));
const fs=require('node:fs'),path=require('node:path');
const dest=path.join(__dirname,'../data/ch06_model_error.csv');
fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,csv);

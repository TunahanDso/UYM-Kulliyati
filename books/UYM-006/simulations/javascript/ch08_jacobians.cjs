// UYM-006 ch08: deterministic differential kinematics regression.
function experiment(){
const {sin,cos,PI,hypot,abs}=Math;
const assert=(v,m)=>{if(!v)throw Error(m)};
const I=[[1,0,0],[0,1,0],[0,0,1]],zero=[0,0,0],ex=[1,0,0],ey=[0,1,0],ez=[0,0,1];
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),sc=(v,k)=>v.map(x=>x*k),norm=v=>hypot(...v),maxabs=v=>Math.max(...v.map(abs));
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const tr=A=>A[0].map((_,i)=>A.map(r=>r[i])),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))),mv=(A,v)=>A.map(r=>dot(r,v)),merr=(A,B)=>Math.max(...A.map((r,i)=>maxabs(sub(r,B[i]))));
const rx=a=>[[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]],ry=a=>[[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]],rz=a=>[[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]];
const T=(R=I,p=zero)=>({R,p}),mul=(A,B)=>T(mm(A.R,B.R),add(mv(A.R,B.p),A.p)),inv=A=>T(tr(A.R),sc(mv(tr(A.R),A.p),-1));
const X=x=>T(I,[x,0,0]),Z=z=>T(I,[0,0,z]);
const adj=(A,s)=>{const w=mv(A.R,s.slice(0,3));return [...w,...add(mv(A.R,s.slice(3)),cross(A.p,w))]};
const ad=(a,b)=>[...cross(a.slice(0,3),b.slice(0,3)),...add(cross(a.slice(3),b.slice(0,3)),cross(a.slice(0,3),b.slice(3)))];
function rot(w,q){const [x,y,z]=w,c=cos(q),s=sin(q),d=1-c;return [[c+x*x*d,x*y*d-z*s,x*z*d+y*s],[y*x*d+z*s,c+y*y*d,y*z*d-x*s],[z*x*d-y*s,z*y*d+x*s,c+z*z*d]]}
function exp(s,q){const w=s.slice(0,3),v=s.slice(3);if(norm(w)<1e-14)return T(I,sc(v,q));const R=rot(w,q),u=cross(w,v);return T(R,add(sub(u,mv(R,u)),sc(w,dot(w,v)*q)))}
const joint=(a,type,P=T(),C=T())=>({a,type,P,C});
const models=[
 {name:"2R",j:[joint(ez,"R",T(),X(.4)),joint(ez,"R",T(),X(.3))]},
 {name:"SCARA",j:[joint(ez,"R",Z(.5),X(.4)),joint(ez,"R",T(),X(.3)),joint([0,0,-1],"P"),joint(ez,"R")]},
 {name:"6R",j:[joint(ez,"R",Z(.25)),joint(ey,"R",T(),X(.4)),joint(ey,"R",T(),X(.3)),joint(ex,"R"),joint(ey,"R"),joint(ex,"R",T(),X(.1))]}
];
function fk(j,q,H=T()){let G=T(),axes=[],origins=[];for(let i=0;i<j.length;i++){const k=j[i],A=mul(G,k.P);axes.push(mv(A.R,k.a));origins.push(A.p);G=mul(mul(A,k.type==="R"?T(rot(k.a,q[i])):T(I,sc(k.a,q[i]))),k.C)}return {T:mul(G,H),axes,origins}}
const column=(j,z,o,p)=>j.type==="R"?[...z,...cross(z,sub(p,o))]:[0,0,0,...z];
function geom(j,q,H=T()){const f=fk(j,q,H);return {...f,J:tr(j.map((k,i)=>column(k,f.axes[i],f.origins[i],f.T.p)))}}
function timeGeom(j,q,dq,H=T()){const g=geom(j,q,H),dp=mv(g.J,dq).slice(3),cols=[];for(let i=0;i<j.length;i++){let pre=[0,0,0,0,0,0];for(let k=0;k<i;k++)pre=add(pre,sc(column(j[k],g.axes[k],g.origins[k],g.origins[i]),dq[k]));const dz=cross(pre.slice(0,3),g.axes[i]);cols.push(j[i].type==="R"?[...dz,...add(cross(dz,sub(g.T.p,g.origins[i])),cross(g.axes[i],sub(dp,pre.slice(3))))]:[0,0,0,...dz])}return tr(cols)}
function home(j,H=T()){const f=fk(j,j.map(()=>0),H);return {M:f.T,S:j.map((k,i)=>k.type==="R"?[...f.axes[i],...sc(cross(f.axes[i],f.origins[i]),-1)]:[0,0,0,...f.axes[i]])}}
function space(S,q,dq){let G=T(),cols=[],dcols=[],prefix=[0,0,0,0,0,0];for(let i=0;i<S.length;i++){const c=adj(G,S[i]);cols.push(c);dcols.push(ad(prefix,c));prefix=add(prefix,sc(c,dq[i]));G=mul(G,exp(S[i],q[i]))}return {J:tr(cols),dJ:tr(dcols),G}}
function body(S,M,q){const B=S.map(s=>adj(inv(M),s));let G=T(),cols=[];for(let i=B.length-1;i>=0;i--){cols.unshift(adj(inv(G),B[i]));G=mul(exp(B[i],q[i]),G)}return tr(cols)}
function fd(j,q,H,h){const g=fk(j,q,H).T,cols=[];for(let i=0;i<q.length;i++){const a=q.slice(),b=q.slice();a[i]+=h;b[i]-=h;const A=fk(j,a,H).T,B=fk(j,b,H).T,D=A.R.map((r,k)=>sc(sub(r,B.R[k]),1/(2*h))),K=mm(D,tr(g.R)),w=[(K[2][1]-K[1][2])/2,(K[0][2]-K[2][0])/2,(K[1][0]-K[0][1])/2];cols.push([...w,...sc(sub(A.p,B.p),1/(2*h))])}return tr(cols)}
const pJ=q=>[[-.4*sin(q[0])-.3*sin(q[0]+q[1]),-.3*sin(q[0]+q[1])],[.4*cos(q[0])+.3*cos(q[0]+q[1]),.3*cos(q[0]+q[1])]];
const pdJ=(q,d)=>[[-.4*d[0]*cos(q[0])-.3*(d[0]+d[1])*cos(q[0]+q[1]),-.3*(d[0]+d[1])*cos(q[0]+q[1])],[-.4*d[0]*sin(q[0])-.3*(d[0]+d[1])*sin(q[0]+q[1]),-.3*(d[0]+d[1])*sin(q[0]+q[1])]];
let seed=6008;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},ang=()=>PI*(2*rnd()-1),randvec=n=>Array.from({length:n},()=>2*rnd()-1);
const metrics={linearFD:0,angularFD:0,spaceToGeometric:0,bodyToGeometric:0,bodyAdjoint:0,spaceDerivative:0,geometricDerivative:0,accelerationFD:0,power:0,spaceTorque:0,bodyTorque:0,toolShift:0,twoRAnalytic:0,twoRDerivative:0,scaraAnalytic:0};
const rec=(k,e)=>metrics[k]=Math.max(metrics[k],e);
const fixed=[];
for(let k=0;k<1000;k++)for(const m of models){
 const j=m.j,q=j.map(i=>i.type==="P"?.2*rnd():ang()),dq=randvec(j.length),ddq=randvec(j.length),H=T(rx(.2),[.05,.02,-.01]),f=geom(j,q,H),h=1e-6,D=fd(j,q,H,h),g=f.J;
 rec("linearFD",merr(g.slice(3),D.slice(3)));rec("angularFD",merr(g.slice(0,3),D.slice(0,3)));
 const {M,S}=home(j,H),s=space(S,q,dq),b=body(S,M,q);
 rec("spaceToGeometric",merr(g,tr(tr(s.J).map(v=>[...v.slice(0,3),...add(v.slice(3),cross(v.slice(0,3),f.T.p))]))));
 rec("bodyToGeometric",merr(g,tr(tr(b).map(v=>[...mv(f.T.R,v.slice(0,3)),...mv(f.T.R,v.slice(3))]))));
 rec("bodyAdjoint",merr(b,tr(tr(s.J).map(v=>adj(inv(f.T),v)))));
 const qa=add(q,sc(dq,h)),qb=sub(q,sc(dq,h)),sa=space(S,qa,dq).J,sb=space(S,qb,dq).J;
 rec("spaceDerivative",merr(s.dJ,sa.map((r,i)=>sc(sub(r,sb[i]),1/(2*h)))));
 const dg=timeGeom(j,q,dq,H),ga=geom(j,qa,H).J,gb=geom(j,qb,H).J;
 rec("geometricDerivative",merr(dg,ga.map((r,i)=>sc(sub(r,gb[i]),1/(2*h)))));
 const ht=1e-4,plus=add(add(q,sc(dq,ht)),sc(ddq,.5*ht*ht)),minus=add(sub(q,sc(dq,ht)),sc(ddq,.5*ht*ht));
 const acc=sc(add(sub(fk(j,plus,H).T.p,sc(f.T.p,2)),fk(j,minus,H).T.p),1/(ht*ht));
 rec("accelerationFD",maxabs(sub(acc,add(mv(g,ddq),mv(dg,dq)).slice(3))));
 const F=randvec(6),tau=mv(tr(g),F),force=F.slice(3),Fs=[...add(F.slice(0,3),cross(f.T.p,force)),...force],Fb=[...mv(tr(f.T.R),F.slice(0,3)),...mv(tr(f.T.R),force)];
 rec("power",abs(dot(tau,dq)-dot(F,mv(g,dq))));rec("spaceTorque",maxabs(sub(tau,mv(tr(s.J),Fs))));rec("bodyTorque",maxabs(sub(tau,mv(tr(b),Fb))));
 const flange=geom(j,q),r=sub(f.T.p,flange.T.p);rec("toolShift",merr(g,tr(tr(flange.J).map(v=>[...v.slice(0,3),...add(v.slice(3),cross(v.slice(0,3),r))]))));
 if(m.name==="2R"){rec("twoRAnalytic",merr(flange.J.slice(3,5),pJ(q)));rec("twoRDerivative",merr(timeGeom(j,q,dq).slice(3,5),pdJ(q,dq)))}
 if(m.name==="SCARA"){const a=pJ(q),A=[[...a[0],0,0],[...a[1],0,0],[0,0,-1,0],[1,1,0,1]];rec("scaraAnalytic",merr(A,[...flange.J.slice(3),flange.J[2]]))}
 if(k<20)fixed.push({j,q,H,g});
}
for(const [k,e] of Object.entries(metrics)){const tol=k==="accelerationFD"?1e-6:k.includes("FD")||k==="spaceDerivative"||k==="geometricDerivative"?1e-8:1e-10;assert(e<tol,k+" "+e)}
const J=pJ([0,PI/2]),dq=[.2,-.1],F=[10,5],velocity=mv(J,dq),torque=mv(tr(J),F),power=dot(torque,dq);assert(norm(sub(velocity,[-.03,.08]))<1e-12&&norm(sub(torque,[-1,-3]))<1e-12&&abs(power-.1)<1e-12,"fixed reference");
const centripetal=mv(pdJ([0,0],[1,0]),[1,0]);assert(norm(sub(centripetal,[-.7,0]))<1e-12,"centripetal");
const rows=["step,linear_error,angular_error"];for(const h of [1e-2,1e-3,1e-4,1e-5,1e-6,1e-7,1e-8,1e-9]){let l=0,a=0;for(const f of fixed){const D=fd(f.j,f.q,f.H,h);l=Math.max(l,merr(f.g.slice(3),D.slice(3)));a=Math.max(a,merr(f.g.slice(0,3),D.slice(0,3)))}rows.push([h,l,a].join(","))}
return {report:{status:"PASS",randomSets:1000,modelConfigurations:3000,metrics,reference:{velocity,torque,power,centripetal},fdSweepCases:fixed.length,csvRows:rows.length-1},csv:rows.join("\n")+"\n"}
}
const {report,csv}=experiment();
console.log(JSON.stringify(report,null,2));
const fs=require('node:fs'),path=require('node:path');
const dest=path.join(__dirname,'../data/ch08_fd_steps.csv');
fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,csv);

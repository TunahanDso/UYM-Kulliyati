// UYM-006 ch11: moving frames, twists, wrenches and recursive kinematics.
function experiment(){
const {sin,cos,hypot,abs,PI}=Math;
const assert=(x,m)=>{if(!x)throw Error(m)},dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),sc=(a,k)=>a.map(x=>x*k),norm=a=>hypot(...a),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const I=[[1,0,0],[0,1,0],[0,0,1]],zero=[0,0,0],z6=[0,0,0,0,0,0],ex=[1,0,0],ey=[0,1,0],ez=[0,0,1];
const tr=A=>A[0].map((_,i)=>A.map(r=>r[i])),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))),mv=(A,v)=>A.map(r=>dot(r,v)),ma=(A,B)=>A.map((r,i)=>add(r,B[i])),ms=(A,k)=>A.map(r=>sc(r,k)),sk=A=>[(A[2][1]-A[1][2])/2,(A[0][2]-A[2][0])/2,(A[1][0]-A[0][1])/2];
function expR(w){const t=norm(w);if(t<1e-15)return I;const [x,y,z]=sc(w,1/t),c=cos(t),s=sin(t),d=2*sin(t/2)**2;return [[c+x*x*d,x*y*d-z*s,x*z*d+y*s],[y*x*d+z*s,c+y*y*d,y*z*d-x*s],[z*x*d-y*s,z*y*d+x*s,c+z*z*d]]}
const T=(R=I,p=zero)=>({R,p}),mul=(A,B)=>T(mm(A.R,B.R),add(A.p,mv(A.R,B.p))),inv=A=>T(tr(A.R),sc(mv(tr(A.R),A.p),-1));
const adj=(A,V)=>{const w=mv(A.R,V.slice(0,3));return [...w,...add(mv(A.R,V.slice(3)),cross(A.p,w))]};
const dual=(A,F)=>{const f=mv(A.R,F.slice(3));return [...add(mv(A.R,F.slice(0,3)),cross(A.p,f)),...f]};
const ad=(V,U)=>[...cross(V.slice(0,3),U.slice(0,3)),...add(cross(V.slice(3),U.slice(0,3)),cross(V.slice(0,3),U.slice(3)))];
const star=(V,F)=>[...add(cross(V.slice(0,3),F.slice(0,3)),cross(V.slice(3),F.slice(3))),...cross(V.slice(0,3),F.slice(3))];
const poly=(x,v,a,t)=>add(add(x,sc(v,t)),sc(a,.5*t*t));
const joint=(axis,type,P,C)=>({axis,type,P,C});
const chain=[joint(ez,"R",T(I,[0,0,.25]),T(I,[.4,0,0])),joint(ex,"P",T(expR([0,0,.3]),[.01,.02,0]),T(expR([.2,0,0]),[0,.1,0])),joint(ey,"R",T(I,[.05,0,0]),T(I,[.3,0,0])),joint(ex,"R",T(expR([0,.1,0]),zero),T(I,[.1,.02,0]))];
function relative(j,q){const U=j.type==="R"?T(expR(sc(j.axis,q))):T(I,sc(j.axis,q));return mul(mul(j.P,U),j.C)}
function fk(q){let G=T(),frames=[];for(let i=0;i<chain.length;i++){G=mul(G,relative(chain[i],q[i]));frames.push(G)}return frames}
function recurse(q,dq,ddq){let V=z6,D=z6,frames=[];for(let i=0;i<chain.length;i++){const j=chain[i],X=inv(relative(j,q[i])),S=adj(inv(j.C),j.type==="R"?[...j.axis,0,0,0]:[0,0,0,...j.axis]),u=sc(S,dq[i]);V=add(adj(X,V),u);D=add(add(adj(X,D),sc(S,ddq[i])),ad(V,u));frames.push({V,D})}return frames}
let seed=6011;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},vec=(n,k=1)=>Array.from({length:n},()=>k*(2*rnd()-1));
const metrics={transport:0,rigidVelocity:0,rigidAcceleration:0,relativeVelocity:0,relativeAcceleration:0,pointPower:0,dualPower:0,dualComposition:0,adDual:0,adjointDerivative:0,wrenchDerivative:0,twistAxis:0,wrenchAxis:0,chainTwist:0,chainDerivative:0,chainPhysicalAcceleration:0};
const rec=(k,v)=>metrics[k]=Math.max(metrics[k],v),h=1e-4;
for(let k=0;k<1200;k++){
const R=expR(vec(3,2)),p=vec(3),dp=vec(3),ddp=vec(3),w=vec(3),alpha=vec(3),rB=vec(3,.3),drB=vec(3,.3),ddrB=vec(3,.3);
const pose=t=>T(mm(expR(poly(zero,w,alpha,t)),R),poly(p,dp,ddp,t));
const r=mv(R,rB),vr=mv(R,drB),ar=mv(R,ddrB),baseVel=add(dp,cross(w,r)),baseAcc=add(add(ddp,cross(alpha,r)),cross(w,cross(w,r)));
const point=(t,moving)=>{const A=pose(t);return add(A.p,mv(A.R,moving?poly(rB,drB,ddrB,t):rB))};
for(const moving of [false,true]){const plus=point(h,moving),minus=point(-h,moving),mid=point(0,moving),fdv=sc(sub(plus,minus),1/(2*h)),fda=sc(add(sub(plus,sc(mid,2)),minus),1/(h*h)),v=moving?add(baseVel,vr):baseVel,a=moving?add(add(baseAcc,sc(cross(w,vr),2)),ar):baseAcc;rec(moving?"relativeVelocity":"rigidVelocity",norm(sub(v,fdv)));rec(moving?"relativeAcceleration":"rigidAcceleration",norm(sub(a,fda)))}
const x=vec(3),dx=vec(3),xt=t=>mv(pose(t).R,add(x,sc(dx,t)));rec("transport",norm(sub(sc(sub(xt(h),xt(-h)),1/(2*h)),add(mv(R,dx),cross(w,mv(R,x))))));
const A=pose(0),B=T(expR(vec(3)),vec(3)),Vb=[...mv(tr(R),w),...mv(tr(R),dp)],Vs=adj(A,Vb),F=vec(6,5),U=vec(6),Fa=dual(A,F);
rec("dualPower",abs(dot(F,Vb)-dot(Fa,Vs)));rec("dualComposition",norm(sub(dual(mul(A,B),F),dual(A,dual(B,F)))));rec("adDual",abs(dot(star(Vs,F),U)+dot(F,ad(Vs,U))));
const fp=F.slice(3),mp=sub(F.slice(0,3),cross(r,fp));rec("pointPower",abs(dot(F,[...w,...dp])-dot([...mp,...fp],[...w,...baseVel])));
const fdAdj=sc(sub(adj(pose(h),U),adj(pose(-h),U)),1/(2*h));rec("adjointDerivative",norm(sub(fdAdj,ad(Vs,adj(A,U)))));
const dF=vec(6),fdF=sc(sub(dual(pose(h),add(F,sc(dF,h))),dual(pose(-h),sub(F,sc(dF,h)))),1/(2*h));rec("wrenchDerivative",norm(sub(fdF,dual(A,add(dF,star(Vb,F))))));
if(norm(w)>.05){const v=Vs.slice(3),r0=sc(cross(w,v),1/dot(w,w)),pitch=dot(w,v)/dot(w,w);rec("twistAxis",norm(sub(add(v,cross(w,r0)),sc(w,pitch))))}
if(norm(fp)>.05){const m=F.slice(0,3),r0=sc(cross(fp,m),1/dot(fp,fp)),pitch=dot(fp,m)/dot(fp,fp);rec("wrenchAxis",norm(sub(sub(m,cross(r0,fp)),sc(fp,pitch))))}
const q=vec(4,PI);q[1]=.15+.05*(2*rnd()-1);const dq=vec(4,.5),ddq=vec(4,.5),C=recurse(q,dq,ddq),G=fk(q),Gp=fk(poly(q,dq,ddq,h)),Gm=fk(poly(q,dq,ddq,-h));
for(let i=0;i<G.length;i++){const g=G[i],D=ms(ma(Gp[i].R,ms(Gm[i].R,-1)),1/(2*h)),DD=ms(ma(ma(Gp[i].R,ms(g.R,-2)),Gm[i].R),1/(h*h)),wb=sk(mm(tr(g.R),D)),ab=sk(mm(tr(g.R),DD)),v=mv(tr(g.R),sc(sub(Gp[i].p,Gm[i].p),1/(2*h))),acc=mv(tr(g.R),sc(add(sub(Gp[i].p,sc(g.p,2)),Gm[i].p),1/(h*h))),bodyDerivative=sub(acc,cross(wb,v));rec("chainTwist",norm(sub(C[i].V,[...wb,...v])));rec("chainDerivative",norm(sub(C[i].D,[...ab,...bodyDerivative])));rec("chainPhysicalAcceleration",norm(sub(acc,add(C[i].D.slice(3),cross(C[i].V.slice(0,3),C[i].V.slice(3))))))}
}
for(const [k,v] of Object.entries(metrics)){const tol=k.toLowerCase().includes("acceleration")||k==="chainDerivative"?2e-6:k==="transport"||k.toLowerCase().includes("velocity")||k==="chainTwist"||k==="adjointDerivative"||k==="wrenchDerivative"?2e-6:1e-10;assert(v<tol,k+" "+v)}
const r=[.2,0,0],w=[0,0,3],vr=[.1,0,0],centripetal=cross(w,cross(w,r)),coriolis=sc(cross(w,vr),2),velocity=add(cross(w,r),vr),acceleration=add(centripetal,coriolis);
assert(norm(sub(acceleration,[-1.8,.6,0]))<1e-12,"slider");
const rows=["time_s,centripetal_m_s2,coriolis_m_s2,total_acc_m_s2,relative_speed_m_s"];for(let k=0;k<=100;k++){const t=k*.02,R=expR([0,0,3*t]),r=mv(R,[.2+.1*t,0,0]),v=mv(R,vr),c=cross(w,cross(w,r)),co=sc(cross(w,v),2);rows.push([t,norm(c),norm(co),norm(add(c,co)),norm(v)].join(","))}
return {report:{status:"PASS",randomSets:1200,chainFrames:4800,metrics,slider:{velocity,centripetal,coriolis,acceleration},csvRows:101},csv:rows.join("\n")+"\n"}
}
const {report,csv}=experiment();
console.log(JSON.stringify(report,null,2));
const fs=require('node:fs'),path=require('node:path');
const dest=path.join(__dirname,'../data/ch11_rotating_slider.csv');fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,csv);

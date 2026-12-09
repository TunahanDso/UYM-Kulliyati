// UYM-006 ch12: physical inertia and energy regression.
function experiment(){
const {sin,cos,hypot,sqrt,abs,PI}=Math;
const assert=(x,m)=>{if(!x)throw Error(m)},dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),sc=(a,k)=>a.map(x=>x*k),norm=a=>hypot(...a),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const I=[[1,0,0],[0,1,0],[0,0,1]],zero=[0,0,0],hat=([x,y,z])=>[[0,-z,y],[z,0,-x],[-y,x,0]],tr=A=>A[0].map((_,i)=>A.map(r=>r[i])),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))),mv=(A,v)=>A.map(r=>dot(r,v)),ma=(A,B)=>A.map((r,i)=>add(r,B[i])),ms=(A,k)=>A.map(r=>sc(r,k)),me=(A,B)=>Math.max(...A.flatMap((r,i)=>sub(r,B[i]).map(abs))),outer=(a,b)=>a.map(x=>sc(b,x)),shift=(c,m)=>ms(ma(ms(I,dot(c,c)),ms(outer(c,c),-1)),m);
const expR=w=>{const t=norm(w);if(t<1e-15)return I;const H=hat(sc(w,1/t));return ma(ma(I,ms(H,sin(t))),ms(mm(H,H),2*sin(t/2)**2))};
function mass(points){const m=points.reduce((s,p)=>s+p.m,0),c=sc(points.reduce((s,p)=>add(s,sc(p.x,p.m)),zero),1/m),Ic=points.reduce((s,p)=>ma(s,shift(sub(p.x,c),p.m)),ms(I,0));return {m,c,Ic}}
function spatial({m,c,Ic}){const Io=ma(Ic,shift(c,m)),H=ms(hat(c),m);return [...Io.map((r,i)=>[...r,...H[i]]),...ms(H,-1).map((r,i)=>[...r,...ms(I,m)[i]])]}
const adj=(R,p,V)=>{const w=mv(R,V.slice(0,3));return [...w,...add(mv(R,V.slice(3)),cross(p,w))]};
const dual=(R,p,F)=>{const f=mv(R,F.slice(3));return [...add(mv(R,F.slice(0,3)),cross(p,f)),...f]};
const star=(V,F)=>[...add(cross(V.slice(0,3),F.slice(0,3)),cross(V.slice(3),F.slice(3))),...cross(V.slice(0,3),F.slice(3))];
const basis=Array.from({length:6},(_,i)=>Array.from({length:6},(_,j)=>i===j?1:0));
function psd3(A){const scale=Math.max(...A.flat().map(abs),1),tol=1e-12*scale;return me(A,tr(A))<tol&&A.every((r,i)=>r[i]>=-tol)&&[[0,1],[0,2],[1,2]].every(([i,j])=>A[i][i]*A[j][j]-A[i][j]**2>=-tol*scale)&&dot(A[0],cross(A[1],A[2]))>=-tol*scale*scale}
function physical(m,Ic){const trace=Ic.reduce((s,r,i)=>s+r[i],0);return m>0&&psd3(Ic)&&psd3(ma(ms(I,trace/2),ms(Ic,-1)))}
const mass2=q=>[[.216+.096*cos(q[1]),.024+.048*cos(q[1])],[.024+.048*cos(q[1]),.024]],U=q=>9.81*(.56*sin(q[0])+.12*sin(q[0]+q[1])),G=q=>[9.81*(.56*cos(q[0])+.12*cos(q[0]+q[1])),9.81*.12*cos(q[0]+q[1])];
const e=t=>[cos(t),sin(t),0],ep=t=>[-sin(t),cos(t),0];
function twoRef(q,dq){const a=q[0],b=a+q[1],u=dq[0],v=u+dq[1],p1=sc(e(a),.2),p2=add(sc(e(a),.4),sc(e(b),.15)),v1=sc(ep(a),.2*u),v2=add(sc(ep(a),.4*u),sc(ep(b),.15*v));return {K:.5*(1.2*dot(v1,v1)+.8*dot(v2,v2)+.016*u*u+.006*v*v),U:9.81*(1.2*p1[1]+.8*p2[1])}}
let seed=6012;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},vec=(n,k=1)=>Array.from({length:n},()=>k*(2*rnd()-1));
const metrics={center:0,steiner:0,composite:0,energy:0,momentum:0,congruence:0,energyFrame:0,momentumFrame:0,physicalPower:0,twoREnergy:0,twoRPotential:0,gravityGradient:0,payloadEnergy:0,energyDerivative:0};const rec=(k,v)=>metrics[k]=Math.max(metrics[k],v);
let minEigen=Infinity;
for(let k=0;k<1500;k++){
const pts=Array.from({length:8},()=>({m:.05+rnd(),x:vec(3,.5)})),b=mass(pts),S=spatial(b),V=vec(6),w=V.slice(0,3),v=V.slice(3),H=mv(S,V);
assert(physical(b.m,b.Ic),"physical");
rec("center",norm(pts.reduce((s,p)=>add(s,sc(sub(p.x,b.c),p.m)),zero)));
rec("steiner",me(ma(b.Ic,shift(b.c,b.m)),pts.reduce((s,p)=>ma(s,shift(p.x,p.m)),ms(I,0))));
const groups=[mass(pts.slice(0,4)),mass(pts.slice(4))];rec("composite",me(b.Ic,groups.reduce((s,p)=>ma(s,ma(p.Ic,shift(sub(p.c,b.c),p.m))),ms(I,0))));
let K=0,P=zero,L=zero;for(const p of pts){const vp=add(v,cross(w,p.x)),mom=sc(vp,p.m);K+=.5*dot(vp,mom);P=add(P,mom);L=add(L,cross(p.x,mom))}
rec("energy",abs(K-.5*dot(V,H)));rec("momentum",norm(sub(H,[...L,...P])));
const R=expR(vec(3,2)),p=vec(3),transformed=mass(pts.map(x=>({m:x.m,x:add(p,mv(R,x.x))}))),SA=spatial(transformed),Ri=tr(R),pi=sc(mv(Ri,p),-1),cong=tr(basis.map(e=>dual(R,p,mv(S,adj(Ri,pi,e)))));
rec("congruence",me(SA,cong));const VA=adj(R,p,V),HA=mv(SA,VA);rec("energyFrame",abs(.5*dot(VA,HA)-K));rec("momentumFrame",norm(sub(HA,dual(R,p,H))));
const D=vec(6),F=add(mv(S,D),star(V,H));rec("physicalPower",abs(dot(F,V)-dot(D,H)));const ht=1e-5,energy=x=>.5*dot(x,mv(S,x));rec("energyDerivative",abs((energy(add(V,sc(D,ht)))-energy(sub(V,sc(D,ht))))/(2*ht)-dot(F,V)));
const q=vec(2,PI),dq=vec(2),M=mass2(q),ref=twoRef(q,dq);rec("twoREnergy",abs(.5*dot(dq,mv(M,dq))-ref.K));rec("twoRPotential",abs(U(q)-ref.U));const grad=q.map((_,i)=>{let a=q.slice(),b=q.slice();a[i]+=ht;b[i]-=ht;return (U(a)-U(b))/(2*ht)});rec("gravityGradient",norm(sub(grad,G(q))));
const vt=add(sc(ep(q[0]),.4*dq[0]),sc(ep(q[0]+q[1]),.3*(dq[0]+dq[1]))),J=tr([add(sc(ep(q[0]),.4),sc(ep(q[0]+q[1]),.3)),sc(ep(q[0]+q[1]),.3)]),dM=ms(mm(tr(J),J),.25);rec("payloadEnergy",abs(.5*dot(dq,mv(dM,dq))-.125*dot(vt,vt)));
const t=M[0][0]+M[1][1],d=M[0][0]*M[1][1]-M[0][1]**2;minEigen=Math.min(minEigen,2*d/(t+sqrt(t*t-4*d)));
}
for(const [k,v] of Object.entries(metrics))assert(v<(k==="gravityGradient"||k==="energyDerivative"?1e-7:1e-10),k+" "+v);
assert(!physical(1,[[1,0,0],[0,1,0],[0,0,3]])&&!physical(-1,I)&&physical(1,[[0,0,0],[0,1,0],[0,0,1]]),"physical edge");
const home=mass2([0,0]),homeG=G([0,0]),payloadGravity=[.25*9.81*.7,.25*9.81*.3];assert(abs(home[0][0]*home[1][1]-home[0][1]**2-.002304)<1e-12,"home");
const rows=["q2_deg,m11,m12,m22,lambda_min,lambda_max,det"];let minSweep=Infinity;for(let i=-180;i<=180;i++){const M=mass2([0,i*PI/180]),t=M[0][0]+M[1][1],d=M[0][0]*M[1][1]-M[0][1]**2,hi=(t+sqrt(t*t-4*d))/2,lo=d/hi;minSweep=Math.min(minSweep,lo);assert(lo>0,"mass SPD");rows.push([i,M[0][0],M[0][1],M[1][1],lo,hi,d].join(","))}
return {report:{status:"PASS",randomSets:1500,metrics,minEigen,minSweep,home,homeG,payloadGravity,csvRows:361,physicalEdgeCases:3},csv:rows.join("\n")+"\n"}
}
const {report,csv}=experiment();
console.log(JSON.stringify(report,null,2));
const fs=require('node:fs'),path=require('node:path');
const dest=path.join(__dirname,'../data/ch12_mass_matrix.csv');fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,csv);

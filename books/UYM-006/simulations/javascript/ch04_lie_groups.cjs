// UYM-006 ch04: deterministic Lie-group numerical regression.
function experiment(){
const {sin,cos,atan2,sqrt,hypot,abs,PI}=Math;
const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
const I=[[1,0,0],[0,1,0],[0,0,1]],zero=[0,0,0];
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),sc=(v,k)=>v.map(x=>x*k),norm=v=>hypot(...v),unit=v=>sc(v,1/norm(v));
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const hat=([x,y,z])=>[[0,-z,y],[z,0,-x],[-y,x,0]];
const tr=A=>A[0].map((_,i)=>A.map(r=>r[i])),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))),mv=(A,x)=>A.map(r=>dot(r,x)),ma=(A,B)=>A.map((r,i)=>add(r,B[i])),ms=(A,k)=>A.map(r=>sc(r,k)),me=(A,B)=>Math.max(...A.flatMap((r,i)=>sub(r,B[i]).map(abs))),ve=(a,b)=>norm(sub(a,b)),frob=(A,B)=>norm(A.flatMap((r,i)=>sub(r,B[i])));
const det=A=>dot(A[0],cross(A[1],A[2]));
const valid=R=>R.length===3&&R.every(r=>r.length===3&&r.every(Number.isFinite))&&me(mm(tr(R),R),I)<1e-9&&abs(det(R)-1)<1e-9;
function coeff(t){const t2=t*t;if(t<1e-3)return [1-t2/6+t2*t2/120,.5-t2/24+t2*t2/720,1/6-t2/120+t2*t2/5040,1/12+t2/720+t2*t2/30240];return [sin(t)/t,2*(sin(t/2)/t)**2,(t-sin(t))/(t2*t),(1-(t/2)*cos(t/2)/sin(t/2))/t2]}
function combination(phi,a,b){const H=hat(phi);return ma(ma(I,ms(H,a)),ms(mm(H,H),b))}
const exp3=phi=>{const [a,b]=coeff(norm(phi));return combination(phi,a,b)};
const jl=phi=>{const [,b,c]=coeff(norm(phi));return combination(phi,b,c)};
const jli=phi=>{const [,,,d]=coeff(norm(phi));return combination(phi,-.5,d)};
function log3(R){assert(valid(R),"invalid rotation");const [a,b,c]=R,cs=[1+a[0]+b[1]+c[2],1+a[0]-b[1]-c[2],1-a[0]+b[1]-c[2],1-a[0]-b[1]+c[2]];const k=cs.indexOf(Math.max(...cs)),v=sqrt(Math.max(0,cs[k]))/2,d=4*v;let q=unit(k===0?[v,(c[1]-b[2])/d,(a[2]-c[0])/d,(b[0]-a[1])/d]:k===1?[(c[1]-b[2])/d,v,(a[1]+b[0])/d,(a[2]+c[0])/d]:k===2?[(a[2]-c[0])/d,(a[1]+b[0])/d,v,(b[2]+c[1])/d]:[(b[0]-a[1])/d,(a[2]+c[0])/d,(b[2]+c[1])/d,v]);if(q[0]<0)q=sc(q,-1);const u=q.slice(1),s=norm(u);return sc(u,s<1e-12?2:2*atan2(s,q[0])/s)}
const T=(R=I,p=zero)=>({R,p}),mul=(A,B)=>T(mm(A.R,B.R),add(mv(A.R,B.p),A.p)),inv=A=>T(tr(A.R),sc(mv(tr(A.R),A.p),-1)),apply=(A,p)=>add(mv(A.R,p),A.p),te=(A,B)=>Math.max(me(A.R,B.R),ve(A.p,B.p));
const exp6=x=>{const phi=x.slice(0,3);return T(exp3(phi),mv(jl(phi),x.slice(3)))};
const log6=A=>{const phi=log3(A.R);return [...phi,...mv(jli(phi),A.p)]};
const adj=(A,x)=>{const w=mv(A.R,x.slice(0,3));return [...w,...add(mv(A.R,x.slice(3)),cross(A.p,w))]};
const dual=(A,f)=>{const force=mv(A.R,f.slice(3));return [...add(mv(A.R,f.slice(0,3)),cross(A.p,force)),...force]};
let seed=6004;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},v=()=>Array.from({length:3},()=>2*rand()-1),ang=()=>PI*(2*rand()-1);
const mx={rotationRoundtrip:0,poseRoundtrip:0,jacobianInverse:0,leftDerivative:0,rightDerivative:0,adjointComposition:0,adjointInverse:0,expConjugacy:0,power:0,poe2R:0,commutator:0,interpolationIncrement:0};
const rec=(k,e)=>mx[k]=Math.max(mx[k],e);
for(let i=0;i<2000;i++){
const phi=sc(unit(v()),ang()),rho=v(),x=[...phi,...rho],A=exp6(x),B=exp6([...sc(unit(v()),ang()),...v()]),z=[...v(),...v()],f=[...v(),...v()];
rec("rotationRoundtrip",me(exp3(log3(A.R)),A.R));rec("poseRoundtrip",te(exp6(log6(A)),A));rec("jacobianInverse",me(mm(jl(phi),jli(phi)),I));
const delta=sc(unit(v()),1e-6),R=exp3(phi),Rp=exp3(add(phi,delta)),Rm=exp3(sub(phi,delta));
const central=ms(ma(Rp,ms(Rm,-1)),.5);const left=mm(central,tr(R)),right=mm(tr(R),central);rec("leftDerivative",me(left,hat(mv(jl(phi),delta)))/1e-6);rec("rightDerivative",me(right,hat(mv(jl(sc(phi,-1)),delta)))/1e-6);
rec("adjointComposition",ve(adj(mul(A,B),z),adj(A,adj(B,z))));rec("adjointInverse",ve(adj(inv(A),adj(A,z)),z));rec("expConjugacy",te(exp6(adj(A,z)),mul(mul(A,exp6(z)),inv(A))));rec("power",abs(dot(dual(A,f),adj(A,z))-dot(f,z)));
const a=ang(),b=ang(),P=mul(mul(exp6([0,0,a,0,0,0]),exp6([0,0,b,0,-.4*b,0])),T(I,[.7,0,0]));rec("poe2R",ve(P.p,[.4*cos(a)+.3*cos(a+b),.4*sin(a)+.3*sin(a+b),0]));
const u=v(),w=v();rec("commutator",me(ma(mm(hat(u),hat(w)),ms(mm(hat(w),hat(u)),-1)),hat(cross(u,w))));
const dx=log6(mul(inv(A),B)),s=rand()*.8,ds=.1,P0=mul(A,exp6(sc(dx,s))),P1=mul(A,exp6(sc(dx,s+ds)));rec("interpolationIncrement",te(mul(inv(P0),P1),exp6(sc(dx,ds))));
}
for(const [k,e] of Object.entries(mx))assert(e<(k.endsWith("Derivative")?1e-8:1e-9),k+" "+e);
for(const n of [[1,0,0],[0,1,0],[0,0,1],unit([1,1,1])])for(const a of [0,1e-14,1e-8,1e-3,PI-1e-12,PI]){const X=exp6([...sc(n,a),.3,-.7,.1]);assert(te(exp6(log6(X)),X)<1e-9,"endpoint");}
const screw=exp6([0,0,PI/2,0,-.4*PI/2,0]);assert(ve(screw.p,[.4,-.4,0])<1e-12&&ve(apply(screw,[.4,0,0]),[.4,0,0])<1e-12,"off-axis");
const example=exp6([0,0,PI/2,1,0,0]);assert(ve(example.p,[2/PI,2/PI,0])<1e-12,"coupled translation");
let E=I,G=I;const omega=[.3,-.4,.5],dt=.01,dR=exp3(sc(omega,dt)),dE=ma(I,ms(hat(omega),dt));const rows=["time,euler_residual,exp_residual,euler_plot,exp_plot"];for(let k=0;k<=1000;k++){if(k%10===0){const a=frob(mm(tr(E),E),I),b=frob(mm(tr(G),G),I);rows.push([k*dt,a,b,Math.max(a,1e-16),Math.max(b,1e-16)].join(","))}if(k<1000){E=mm(E,dE);G=mm(G,dR)}}
const integration={eulerOrthogonality:frob(mm(tr(E),E),I),expOrthogonality:frob(mm(tr(G),G),I),expReferenceError:me(G,exp3(sc(omega,10)))};
assert(integration.eulerOrthogonality>.01&&integration.expOrthogonality<1e-10&&integration.expReferenceError<1e-10,"integration");
return {report:{status:"PASS",randomCases:2000,metrics:mx,integration,endpointCases:24,integrationSteps:1000,csvRows:rows.length-1},csv:rows.join("\n")+"\n"};
}
const {report,csv}=experiment();
console.log(JSON.stringify(report,null,2));
const fs=require('node:fs'),path=require('node:path');
const dest=path.join(__dirname,'../data/ch04_integration.csv');
fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,csv);

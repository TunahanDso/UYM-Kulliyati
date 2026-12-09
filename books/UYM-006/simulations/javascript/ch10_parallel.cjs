// UYM-006 ch10: closed-chain and parallel robot regression.
function experiment(){
const {sin,cos,atan2,acos,sqrt,hypot,abs,PI}=Math;
const assert=(v,m)=>{if(!v)throw Error(m)},dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),sc=(v,k)=>v.map(x=>x*k),norm=v=>hypot(...v),unit=v=>sc(v,1/norm(v)),e=t=>[cos(t),sin(t)],perp=([x,y])=>[-y,x],wrap=t=>atan2(sin(t),cos(t));
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const tr=A=>A[0].map((_,i)=>A.map(r=>r[i])),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c))),mv=(A,v)=>A.map(r=>dot(r,v)),maxabs=v=>Math.max(...v.map(abs));
const I=[[1,0,0],[0,1,0],[0,0,1]],ez=[0,0,1];
function linear(A,b){const M=A.map((r,i)=>[...r,b[i]]),n=b.length;for(let i=0;i<n;i++){let k=i;for(let j=i+1;j<n;j++)if(abs(M[j][i])>abs(M[k][i]))k=j;if(abs(M[k][i])<1e-12)return null;[M[k],M[i]]=[M[i],M[k]];for(let j=i+1;j<n;j++){const f=M[j][i]/M[i][i];for(let l=i;l<=n;l++)M[j][l]-=f*M[i][l]}}const x=Array(n).fill(0);for(let i=n-1;i>=0;i--)x[i]=(M[i][n]-dot(M[i].slice(i+1,n),x.slice(i+1)))/M[i][i];return x}
function circles(B,D,b,c){const s=norm(sub(D,B));if(s<1e-13)return {status:abs(b-c)<1e-13?"family":"unreachable",ps:[]};if(s>b+c+1e-12||s<abs(b-c)-1e-12)return {status:"unreachable",ps:[]};const n=sc(sub(D,B),1/s),k=(b*b-c*c+s*s)/(2*s),h=sqrt(Math.max(0,b*b-k*k)),P=add(B,sc(n,k));return {status:h<1e-8?"tangent":"regular",ps:h<1e-8?[P]:[add(P,sc(perp(n),h)),sub(P,sc(perp(n),h))]}}
const a=.2,b=.45,c=.4,d=.5;
function four(alpha,branch){const B=sc(e(alpha),a),D=[d,0],P=circles(B,D,b,c).ps[branch];assert(P,"fourbar branch");return {B,P,angles:[atan2(P[1]-B[1],P[0]-B[0]),atan2(P[1],P[0]-d)]}}
function fourVel(alpha,v,branch){const {angles:[beta,gamma]}=four(alpha,branch),A=tr([sc(perp(e(beta)),b),sc(perp(e(gamma)),-c)]);return {A,angles:[beta,gamma],vel:linear(A,sc(perp(e(alpha)),-a*v))}}
const A5=[[-.2,0],[.2,0]],a5=.25,b5=.35;
function fiveIK(p){return A5.map(A=>{const r=sub(p,A),l=norm(r),cosine=(l*l+a5*a5-b5*b5)/(2*l*a5);assert(abs(cosine)<=1,"fivebar reachable");return atan2(r[1],r[0])+acos(cosine)})}
function fiveFK(q){const B=A5.map((A,i)=>add(A,sc(e(q[i]),a5)));return {B,...circles(B[0],B[1],b5,b5)}}
const es=Array.from({length:3},(_,i)=>[cos(2*PI*i/3),sin(2*PI*i/3),0]),Rb=.25,Rp=.08,da=.2,db=.45;
function deltaIK(p){return es.map(v=>{const d=add(p,sc(v,Rp-Rb)),x=dot(d,v),y=-d[2],M=hypot(x,y),K=(dot(d,d)+da*da-db*db)/(2*da);assert(M>0&&abs(K/M)<=1,"delta IK");return atan2(y,x)-acos(K/M)})}
function centers(q){return es.map((v,i)=>add(sc(v,Rb-Rp+da*cos(q[i])),sc(ez,-da*sin(q[i]))))}
function spheres(C,r){const u=sub(C[1],C[0]),v=sub(C[2],C[0]),ex=unit(u),i=dot(ex,v),t=sub(v,sc(ex,i)),j=norm(t);if(j<1e-12)return [];const ey=sc(t,1/j),ez=cross(ex,ey),x=norm(u)/2,y=(dot(v,v)-2*i*x)/(2*j),h2=r*r-x*x-y*y;if(h2< -1e-12)return [];const p=add(C[0],add(sc(ex,x),sc(ey,y))),h=sqrt(Math.max(0,h2));return [add(p,sc(ez,h)),sub(p,sc(ez,h))]}
const base=[15,75,135,195,255,315].map(t=>[...sc(e(t*PI/180),.35),0]),platform=[35,55,155,175,275,295].map(t=>[...sc(e(t*PI/180),.22),0]);
function expR(w){const t=norm(w);if(t<1e-15)return I;const [x,y,z]=sc(w,1/t),c=cos(t),s=sin(t),d=1-c;return [[c+x*x*d,x*y*d-z*s,x*z*d+y*s],[y*x*d+z*s,c+y*y*d,y*z*d-x*s],[z*x*d-y*s,z*y*d+x*s,c+z*z*d]]}
function stewart(R,p){const rows=platform.map((b,i)=>{const r=mv(R,b),s=sub(add(p,r),base[i]),L=norm(s),n=sc(s,1/L);return {L,k:[...cross(r,n),...n]}});return {L:rows.map(r=>r.L),K:rows.map(r=>r.k)}}
function perturb(R,p,g,h){return {R:mm(expR(sc(g.slice(0,3),h)),R),p:add(p,sc(g.slice(3),h))}}
function forward(L,R,p){for(let it=0;it<30;it++){const s=stewart(R,p),err=sub(L,s.L);if(norm(err)<1e-11)return {R,p,it,err:norm(err),ok:true};const delta=linear(s.K,err);if(!delta)return {ok:false,it};let accepted=false;for(let k=0;k<10;k++){const z=perturb(R,p,delta,2**(-k));if(norm(sub(L,stewart(z.R,z.p).L))<norm(err)){R=z.R;p=z.p;accepted=true;break}}if(!accepted)return {ok:false,it}}return {ok:false,it:30}}
let seed=6010;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},sym=()=>2*rnd()-1,vec=(n,k)=>Array.from({length:n},()=>k*sym());
const metrics={fourClosure:0,fourVelocity:0,fourAcceleration:0,fiveClosure:0,fiveVelocity:0,fivePower:0,deltaClosure:0,deltaFK:0,deltaVelocity:0,stewartVelocity:0,stewartPower:0,stewartFKLength:0,stewartFKPosition:0,stewartFKRotation:0};const rec=(k,v)=>metrics[k]=Math.max(metrics[k],v);
let fkPass=0,totalIterations=0;
const h=1e-5;
for(let k=0;k<1000;k++){
const alpha=2*PI*rnd(),ad=sym(),addot=sym();
for(let branch=0;branch<2;branch++){const z=four(alpha,branch),f=fourVel(alpha,ad,branch),[beta,gamma]=f.angles,[bd,gd]=f.vel;rec("fourClosure",Math.max(abs(norm(sub(z.P,z.B))-b),abs(norm(sub(z.P,[d,0]))-c)));const plus=four(alpha+h*ad+.5*h*h*addot,branch),minus=four(alpha-h*ad+.5*h*h*addot,branch),vfd=plus.angles.map((x,i)=>wrap(x-minus.angles[i])/(2*h));rec("fourVelocity",maxabs(sub(vfd,f.vel)));const rhs=add(add(sc(perp(e(alpha)),-a*addot),sc(e(alpha),a*ad*ad)),sub(sc(e(beta),b*bd*bd),sc(e(gamma),c*gd*gd))),acc=linear(f.A,rhs);const vp=fourVel(alpha+h*ad+.5*h*h*addot,ad+h*addot,branch).vel,vm=fourVel(alpha-h*ad+.5*h*h*addot,ad-h*addot,branch).vel;rec("fourAcceleration",maxabs(sub(acc,sc(sub(vp,vm),1/(2*h)))));}
const p5=[.07*sym(),.30+.04*sym()],q5=fiveIK(p5),f5=fiveFK(q5);rec("fiveClosure",Math.min(...f5.ps.map(p=>norm(sub(p,p5)))));const l=f5.B.map(B=>sub(p5,B)),diag=l.map((r,i)=>dot(r,sc(perp(e(q5[i])),a5))),pd=vec(2,.05),qd=mv(l,pd).map((x,i)=>x/diag[i]);const qplus=fiveIK(add(p5,sc(pd,h))),qminus=fiveIK(sub(p5,sc(pd,h)));rec("fiveVelocity",maxabs(sub(qd,qplus.map((x,i)=>wrap(x-qminus[i])/(2*h)))));const force=vec(2,5),lambda=linear(tr(l),force),tau=lambda.map((x,i)=>x*diag[i]);rec("fivePower",abs(dot(force,pd)-dot(tau,qd)));
const pdelt=[.04*sym(),.04*sym(),-.30+.035*sym()],qdelt=deltaIK(pdelt),C=centers(qdelt);rec("deltaClosure",Math.max(...C.map(c=>abs(norm(sub(pdelt,c))-db))));rec("deltaFK",Math.min(...spheres(C,db).map(p=>norm(sub(p,pdelt)))));const ld=C.map(c=>sub(pdelt,c)),dd=es.map((v,i)=>add(sc(v,-da*sin(qdelt[i])),sc(ez,-da*cos(qdelt[i])))),vel=vec(3,.03),ud=mv(ld,vel).map((x,i)=>x/dot(ld[i],dd[i])),up=deltaIK(add(pdelt,sc(vel,h))),um=deltaIK(sub(pdelt,sc(vel,h)));rec("deltaVelocity",maxabs(sub(ud,up.map((x,i)=>wrap(x-um[i])/(2*h)))));
const R=expR(vec(3,.15)),p=[.03*sym(),.03*sym(),.45+.03*sym()],S=stewart(R,p),g=vec(6,.1),zp=perturb(R,p,g,h),zm=perturb(R,p,g,-h),fd=sc(sub(stewart(zp.R,zp.p).L,stewart(zm.R,zm.p).L),1/(2*h));rec("stewartVelocity",maxabs(sub(fd,mv(S.K,g))));const fl=vec(6,10);rec("stewartPower",abs(dot(fl,mv(S.K,g))-dot(mv(tr(S.K),fl),g)));
if(k<200){const start=perturb(R,p,[...vec(3,.025),...vec(3,.008)],1),sol=forward(S.L,start.R,start.p);assert(sol.ok,"local FK "+k);fkPass++;totalIterations+=sol.it;rec("stewartFKLength",sol.err);rec("stewartFKPosition",norm(sub(sol.p,p)));rec("stewartFKRotation",Math.max(...R.flatMap((r,i)=>r.map((v,j)=>abs(v-sol.R[i][j])))))}
}
for(const [k,v] of Object.entries(metrics))assert(v<(k.includes("Acceleration")?1e-6:k.includes("Velocity")?1e-7:k.includes("FKPosition")||k.includes("FKRotation")?1e-8:1e-9),k+" "+v);
assert(circles([0,0],[3,0],1,1).status==="unreachable"&&circles([0,0],[2,0],1,1).status==="tangent"&&circles([0,0],[0,0],1,1).status==="family","circle boundary");
const symmetric=spheres(centers([0,0,0]),db).map(p=>p[2]).sort((a,b)=>a-b);assert(abs(symmetric[0]+sqrt(.45**2-.37**2))<1e-12,"delta symmetric");
const rows=["alpha_deg,beta_plus_deg,gamma_plus_deg,beta_minus_deg,gamma_minus_deg,det_plus,det_minus"];for(let i=0;i<=360;i++){const f=[0,1].map(b=>fourVel(i*PI/180,1,b));rows.push([i,...f.flatMap(z=>z.angles.map(v=>v*180/PI)),...f.map(z=>z.A[0][0]*z.A[1][1]-z.A[0][1]*z.A[1][0])].join(","))}
return {report:{status:"PASS",randomSets:1000,fourBarBranches:2000,metrics,stewartLocalSolves:fkPass,meanNewtonIterations:totalIterations/fkPass,deltaSymmetricZ:symmetric,csvRows:rows.length-1},csv:rows.join("\n")+"\n"};
}
const {report,csv}=experiment();
console.log(JSON.stringify(report,null,2));
const fs=require('node:fs'),path=require('node:path');
const dest=path.join(__dirname,'../data/ch10_fourbar.csv');fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,csv);

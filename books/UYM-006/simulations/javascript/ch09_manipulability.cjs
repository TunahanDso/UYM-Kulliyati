// UYM-006 ch09: singularity, SVD and manipulability regression.
function experiment(){
const {sin,cos,atan2,acos,sqrt,hypot,abs,PI}=Math;
const assert=(v,m)=>{if(!v)throw Error(m)},dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),sc=(a,k)=>a.map(x=>x*k),norm=a=>hypot(...a),tr=A=>A[0].map((_,i)=>A.map(r=>r[i])),mv=(A,v)=>A.map(r=>dot(r,v)),mm=(A,B)=>A.map(r=>tr(B).map(c=>dot(r,c)));
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const a=.4,b=.3;
const J2=(u,v)=>[[-a*sin(u)-b*sin(u+v),-b*sin(u+v)],[a*cos(u)+b*cos(u+v),b*cos(u+v)]];
function closed(v){const t=a*a+2*b*b+2*a*b*cos(v),d=(a*b*sin(v))**2,hi=(t+sqrt(Math.max(0,t*t-4*d)))/2;return [sqrt(hi),sqrt(d/hi)]}
function svd(A){const C=tr(A).map(v=>v.slice()),n=C.length,V=Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>i===j?1:0));for(let sweep=0;sweep<100;sweep++){let changed=false;for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){const x=C[i],y=C[j],aa=dot(x,x),bb=dot(y,y),g=dot(x,y);if(aa<1e-60||bb<1e-60||abs(g)<=1e-14*sqrt(aa*bb))continue;const theta=.5*atan2(2*g,aa-bb),c=cos(theta),s=sin(theta);C[i]=add(sc(x,c),sc(y,s));C[j]=add(sc(x,-s),sc(y,c));const p=V[i],q=V[j];V[i]=add(sc(p,c),sc(q,s));V[j]=add(sc(p,-s),sc(q,c));changed=true}if(!changed)break}return C.map((x,i)=>({s:norm(x),u:norm(x)>1e-30?sc(x,1/norm(x)):x,v:V[i]})).sort((x,y)=>y.s-x.s)}
function det(A){const M=A.map(r=>r.slice());let d=1;for(let i=0;i<M.length;i++){let j=i;for(let k=i+1;k<M.length;k++)if(abs(M[k][i])>abs(M[j][i]))j=k;if(abs(M[j][i])<1e-18)return 0;if(j!==i){[M[i],M[j]]=[M[j],M[i]];d=-d}d*=M[i][i];for(let k=i+1;k<M.length;k++){const c=M[k][i]/M[i][i];for(let l=i+1;l<M.length;l++)M[k][l]-=c*M[i][l]}}return d}
const I=[[1,0,0],[0,1,0],[0,0,1]],ex=[1,0,0],ey=[0,1,0],ez=[0,0,1];
const rx=t=>[[1,0,0],[0,cos(t),-sin(t)],[0,sin(t),cos(t)]],ry=t=>[[cos(t),0,sin(t)],[0,1,0],[-sin(t),0,cos(t)]],rz=t=>[[cos(t),-sin(t),0],[sin(t),cos(t),0],[0,0,1]];
function J6(q){let R=I,p=[0,0,.25];const axes=[ez,ey,ey,ex,ey,ex],rots=[rz,ry,ry,rx,ry,rx],lengths=[0,a,b,0,0,.1],cols=[];for(let i=0;i<6;i++){cols.push({z:mv(R,axes[i]),o:p});R=mm(R,rots[i](q[i]));p=add(p,mv(R,[lengths[i],0,0]))}return tr(cols.map(({z,o})=>[...z,...cross(z,sub(p,o))]))}
const Jsc=q=>[...J2(q[0],q[1]).map(r=>[...r,0,0]),[0,0,-1,0],[1,1,0,1]];
const r6=q=>a*cos(q[1])+b*cos(q[1]+q[2]);
let seed=6009;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},ang=()=>PI*(2*rnd()-1);
const metrics={svd2:0,svdReconstruction:0,svdOrthogonal:0,yoshikawa:0,rotationInvariance:0,forceDual:0,ellipsoidMembership:0,scaraDet:0,sixDet:0,sixSvdDet:0,scalingPower:0};const rec=(k,v)=>metrics[k]=Math.max(metrics[k],v);
let regular=0,workspaceMin=Infinity,workspaceMax=0;
for(let i=0;i<2000;i++){
 const u=ang(),v=ang(),J=J2(u,v),S=svd(J),ref=closed(v);rec("svd2",Math.max(...S.map((x,j)=>abs(x.s-ref[j]))));rec("rotationInvariance",Math.max(...svd(J2(0,v)).map((x,j)=>abs(x.s-S[j].s))));rec("yoshikawa",abs(S[0].s*S[1].s-a*b*abs(sin(v))));
 const t=ang(),input=[cos(t),sin(t)],y=mv(J,input),coeff=S.map(k=>dot(k.u,y)/k.s);rec("ellipsoidMembership",abs(dot(coeff,coeff)-1));
 for(const k of S){const f=sc(k.u,1/k.s);rec("forceDual",abs(norm(mv(tr(J),f))-1))}
 rec("scaraDet",abs(det(Jsc([u,v,0,0]))+a*b*sin(v)));
 const q=Array.from({length:6},ang),G=J6(q),D=abs(det(G)),pred=abs(r6(q)*a*b*sin(q[2])*sin(q[4])),sv=svd(G);rec("sixDet",abs(D-pred));rec("sixSvdDet",abs(D-sv.reduce((p,k)=>p*k.s,1)));if(sv.at(-1).s>1e-8)regular++;
 const reconstructed=G.map((row,k)=>row.map((_,l)=>sv.reduce((s,c)=>s+c.s*c.u[k]*c.v[l],0)));rec("svdReconstruction",Math.max(...G.flatMap((r,k)=>r.map((x,l)=>abs(x-reconstructed[k][l])))));rec("svdOrthogonal",Math.max(...sv.flatMap((x,k)=>sv.slice(k+1).map(y=>abs(dot(x.u,y.u))))));
 const dq=[rnd(),rnd()],f=[rnd(),rnd()],Dq=[.7,1.2],Dy=[.2,.5],qd=dq.map((x,k)=>x*Dq[k]),yd=mv(J,qd),z=yd.map((x,k)=>x/Dy[k]),fbar=f.map((x,k)=>x*Dy[k]),tau=mv(tr(J),f).map((x,k)=>x*Dq[k]);rec("scalingPower",abs(dot(fbar,z)-dot(tau,dq)));
 const r=hypot(a*cos(u)+b*cos(u+v),a*sin(u)+b*sin(u+v));workspaceMin=Math.min(workspaceMin,r);workspaceMax=Math.max(workspaceMax,r);assert(r>=.1-1e-12&&r<=.7+1e-12,"workspace");
}
for(const [k,v] of Object.entries(metrics))assert(v<(k==="ellipsoidMembership"||k==="forceDual"?1e-8:1e-10),k+" "+v);
const q3=.8,shoulder=PI/2-atan2(b*sin(q3),a+b*cos(q3));
const cases={regular:[.2,.3,.8,.4,.9,.6],shoulder:[.2,shoulder,q3,.4,.9,.6],elbow:[.2,.3,0,.4,.9,.6],wrist:[.2,.3,.8,.4,0,.6],combined:[0,PI/2,0,0,0,0]};
const ranks={};for(const [name,q] of Object.entries(cases)){const s=svd(J6(q)).map(c=>c.s);ranks[name]={rank:s.filter(x=>x>1e-9).length,minSigma:s.at(-1),absDet:abs(det(J6(q)))}}
assert(ranks.regular.rank===6&&ranks.shoulder.rank===5&&ranks.elbow.rank===5&&ranks.wrist.rank===5&&ranks.combined.rank<5,"rank cases");
const optimal=acos(-2*a*b/(a*a+2*b*b))*180/PI;
const rows=["q2_deg,normalized_w,inverse_condition,sigma_max,sigma_min"];for(let v=0;v<=180;v++){const [hi,lo]=closed(v*PI/180);rows.push([v,abs(sin(v*PI/180)),lo/hi,hi,lo].join(","))}
const damping=["q2_deg,inverse_norm,dls_norm,scaled_norm,inverse_error,dls_error,scaled_error"];let selected={};
for(let i=0;i<=180;i++){const deg=.1+i*.5,v=deg*PI/180,J=J2(0,v),s=svd(J).at(-1),target=sc(s.u,.02),direct=sc(s.v,.02/s.s),dls=sc(s.v,.02*s.s/(s.s*s.s+.03**2)),factor=Math.min(1,...direct.filter(x=>abs(x)>0).map(x=>1/abs(x))),scaled=sc(direct,factor),errs=[direct,dls,scaled].map(x=>norm(sub(mv(J,x),target)));assert(scaled.every(x=>abs(x)<=1+1e-12)&&errs[0]<1e-10,"velocity scaling");damping.push([deg,norm(direct),norm(dls),norm(scaled),...errs].join(","));if(i===0)selected={deg,sigmaMin:s.s,inverseNorm:norm(direct),dlsNorm:norm(dls),scaledNorm:norm(scaled),dlsError:errs[1],scaledError:errs[2]}}
return {report:{status:"PASS",randomSets:2000,regularSixSamples:regular,metrics,ranks,optimalConditionDeg:optimal,optimalCondition:closed(optimal*PI/180)[0]/closed(optimal*PI/180)[1],maxManipulabilityDeg:90,workspaceSampleMin:workspaceMin,workspaceSampleMax:workspaceMax,selected,metricsRows:181,dampingRows:181},csv:rows.join("\n")+"\n",damping:damping.join("\n")+"\n"}
}
const {report,csv,damping}=experiment();
console.log(JSON.stringify(report,null,2));
const fs=require('node:fs'),path=require('node:path');
const dest=path.join(__dirname,'../data');fs.mkdirSync(dest,{recursive:true});fs.writeFileSync(path.join(dest,'ch09_metrics.csv'),csv);fs.writeFileSync(path.join(dest,'ch09_damping.csv'),damping);

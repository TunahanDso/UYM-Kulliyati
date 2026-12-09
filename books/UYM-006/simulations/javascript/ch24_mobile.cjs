// UYM-006 ch24: wheeled robot kinematics, odometry, tracking.
function experiment(){
const {sin,cos,abs,hypot,PI,atan2,max,min}=Math, dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),mv=(A,x)=>A.map(r=>dot(r,x)),tr=A=>A[0].map((_,i)=>A.map(r=>r[i])),sub=(a,b)=>a.map((x,i)=>x-b[i]),norm=x=>hypot(...x),assert=(v,m)=>{if(!v)throw Error(m)};
const r=.08,B=.32,L=.45,W=.30,k=.35,R=.08,rho=.22;
const diff=(l,h)=>[r*(l+h)/2, r*(h-l)/B],inv=(v,w)=>[(v-B*w/2)/r,(v+B*w/2)/r];
const sinc=x=>abs(x)<1e-5?1-x*x/6+x**4/120:sin(x)/x;
const step=(p,v,w,h)=>{const a=w*h/2,d=v*h*sinc(a);return [p[0]+d*cos(p[2]+a),p[1]+d*sin(p[2]+a),p[2]+2*a]};
const omni=Array.from({length:3},(_,i)=>{const t=2*PI*i/3;return [-sin(t)/R,cos(t)/R,rho/R]});
const mec=[[1,-1,-k],[1,1,k],[1,1,-k],[1,-1,k]].map(a=>a.map(v=>v/R));
function solve(A,b){const T=A.map((a,i)=>[...a,b[i]]),n=b.length;for(let i=0;i<n;i++){let j=i;for(let s=i+1;s<n;s++)if(abs(T[s][i])>abs(T[j][i]))j=s;[T[i],T[j]]=[T[j],T[i]];assert(abs(T[i][i])>1e-12,"rank");for(let j=i+1;j<n;j++){const f=T[j][i]/T[i][i];for(let l=i;l<=n;l++)T[j][l]-=f*T[i][l]}}const x=Array(n).fill(0);for(let i=n-1;i>=0;i--)x[i]=(T[i][n]-dot(T[i].slice(i+1,n),x.slice(i+1)))/T[i][i];return x}
const ls=(A,b)=>{const t=tr(A);return solve(t.map(a=>t.map(c=>dot(a,c))),mv(t,b))};
let seed=6024;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},vec=(n,s)=>Array.from({length:n},()=>s*(2*rnd()-1));
const metrics={diff:0,composition:0,ackermann:0,omni:0,mecanum:0,power:0,mecanumResidual:0,lyapunov:0};const rec=(k,v)=>metrics[k]=max(metrics[k],v);
for(let i=0;i<2000;i++){const p=vec(3,2),[v,w]=vec(2,1),h=.1*rnd();rec("diff",norm(sub(diff(...inv(v,w)),[v,w])));rec("composition",norm(sub(step(p,v,w,h),step(step(p,v,w,h/2),v,w,h/2))));const curvature=2*(rnd()-.5),vel=2*rnd()-1;
for(const y of [W/2,-W/2]){const delta=atan2(L*curvature,1-y*curvature),xv=vel*(1-y*curvature),yv=vel*L*curvature;rec("ackermann",abs(-sin(delta)*xv+cos(delta)*yv))}
const u=vec(3,1),t=vec(4,2);for(const [name,A] of [["omni",omni],["mecanum",mec]]){const wheels=mv(A,u);rec(name,norm(sub(ls(A,wheels),u)));const tor=t.slice(0,A.length);rec("power",abs(dot(tor,wheels)-dot(mv(tr(A),tor),u)))}
const bad=mv(mec,u).map((x,j)=>x+(j===0?.4:0)),fit=mv(mec,ls(mec,bad));rec("mecanumResidual",norm(mv(tr(mec),sub(bad,fit))));
const [ex,ey,et]=vec(3,1),vd=.35,wd=.35,kx=1.5,ky=4,kt=2,vc=vd*cos(et)+kx*ex,wc=wd+vd*(ky*ey+kt*sin(et)),dex=wc*ey-vc+vd*cos(et),dey=-wc*ex+vd*sin(et),det=wd-wc;rec("lyapunov",abs(ex*dex+ey*dey+sin(et)*det/ky+kx*ex*ex+vd*kt/ky*sin(et)**2))}
for(const [k,v] of Object.entries(metrics))assert(v<1e-9,k+" "+v);
// encoder odometry: cumulative tick quantization, unequal effective radii and right slip.
const h=.01,N=2000,ticks=2048,scale=2*PI/ticks,rows=["t,true_x,true_y,ideal_x,ideal_y,encoder_x,encoder_y,mismatch_x,mismatch_y,mismatch_theta"];let truth=[0,0,0],ideal=[0,0,0],enc=[0,0,0],mis=[0,0,0],angle=[0,0],prev=[0,0],maxIdeal=0,maxEnc=0,maxMis=0;for(let i=0;i<=N;i++){const t=i*h;maxIdeal=max(maxIdeal,norm(sub(truth,ideal)));maxEnc=max(maxEnc,hypot(truth[0]-enc[0],truth[1]-enc[1]));maxMis=max(maxMis,hypot(mis[0]-ideal[0],mis[1]-ideal[1]));if(i%10===0)rows.push([t,...truth.slice(0,2),...ideal.slice(0,2),...enc.slice(0,2),...mis].join(","));if(i===N)break;const v=.35+.1*sin(.4*t),w=.35+.2*cos(.6*t),rates=inv(v,w);truth=step(truth,v,w,h);ideal=step(ideal,...diff(...rates),h);angle=angle.map((x,j)=>x+h*rates[j]);const next=angle.map(x=>Math.round(x/scale)),d=next.map((x,j)=>(x-prev[j])*scale/h);enc=step(enc,...diff(...d),h);prev=next;const sl=t>=8&&t<12?.85:1,vl=.99*r*rates[0],vr=1.02*r*rates[1]*sl;mis=step(mis,(vl+vr)/2,(vr-vl)/B,h)}
assert(maxIdeal<1e-10&&maxMis>.05,"odometry");
const tracking=["t,x,y,xd,yd,position_error,heading_error,wl,wr"];let p=[-.15,.12,.25],ss=0,peak=0,peakWheel=0;for(let i=0;i<=1200;i++){const t=i*h,vd=.35,wd=.35,ref=step([0,0,0],vd,wd,t),dx=ref[0]-p[0],dy=ref[1]-p[1],ex=cos(p[2])*dx+sin(p[2])*dy,ey=-sin(p[2])*dx+cos(p[2])*dy,et=atan2(sin(ref[2]-p[2]),cos(ref[2]-p[2])),v=vd*cos(et)+1.5*ex,w=wd+vd*(4*ey+2*sin(et)),rates=inv(v,w),err=hypot(dx,dy);peak=max(peak,err);peakWheel=max(peakWheel,...rates.map(abs));if(i%10===0)tracking.push([t,...p.slice(0,2),...ref.slice(0,2),err,et,...rates].join(","));if(i<1200){ss+=err*err*h;p=step(p,v,w,h)}}
const finalRef=step([0,0,0],.35,.35,12),finalError=hypot(p[0]-finalRef[0],p[1]-finalRef[1]);assert(finalError<.03,"tracking");
// calibration with independent signed arc length and yaw from ground truth, no slip.
let A=[],d=[],turn=[],yaw=[];for(let i=0;i<200;i++){const [l,h]=vec(2,4),rl=.0792,rr=.0816,base=.325;A.push([l/2,h/2]);d.push((rl*l+rr*h)/2);turn.push(rr*h-rl*l);yaw.push((rr*h-rl*l)/base)}const radii=ls(A,d),base=dot(yaw,turn)/dot(yaw,yaw);assert(norm(sub(radii,[.0792,.0816]))<1e-12&&abs(base-.325)<1e-12,"calibration");
return {report:{status:"PASS",sets:2000,metrics,geometry:{r,B,L,W,k,R,rho},odometry:{duration:20,ticks,maxIdeal,maxEnc,maxMis,finalTruth:truth,finalEncoder:enc,finalMismatch:mis,finalMismatchError:hypot(mis[0]-truth[0],mis[1]-truth[1]),headingMismatch:mis[2]-truth[2]},tracking:{duration:12,rms:Math.sqrt(ss/12),peak,peakWheel,finalError,finalHeading:atan2(sin(finalRef[2]-p[2]),cos(finalRef[2]-p[2]))},calibration:{radii,base},rows:{odom:201,tracking:121}},odom:rows.join("\n")+"\n",tracking:tracking.join("\n")+"\n"}
}
const fs=require('node:fs'),path=require('node:path');const r=experiment();console.log(JSON.stringify(r.report,null,2));const dest=path.join(__dirname,'../data');fs.mkdirSync(dest,{recursive:true});for(const k of ['odom','tracking'])fs.writeFileSync(path.join(dest,'ch24_'+k+'.csv'),r[k]);

// UYM-006 ch25: planar leg IK, contact wrench, LIPM capture.
function experiment(){
const {sin,cos,acos,atan2,sqrt,hypot,cosh,sinh,PI,abs,max,min}=Math, dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),sc=(a,k)=>a.map(v=>v*k),norm=a=>hypot(...a),mv=(A,x)=>A.map(r=>dot(r,x)),tr=A=>A[0].map((_,i)=>A.map(r=>r[i])),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],assert=(v,m)=>{if(!v)throw Error(m)};
const l1=.25,l2=.25,m=12,g=9.81,h=.35,w=sqrt(g/h),a=.28,b=.18,mu=.5,feet=[[a,b,0],[a,-b,0],[-a,b,0],[-a,-b,0]];
const fk=q=>[l1*sin(q[0])+l2*sin(q[0]+q[1]),-l1*cos(q[0])-l2*cos(q[0]+q[1])],J=q=>[[l1*cos(q[0])+l2*cos(q[0]+q[1]),l2*cos(q[0]+q[1])],[l1*sin(q[0])+l2*sin(q[0]+q[1]),l2*sin(q[0]+q[1])]];
function ik(p,sign){const c=(dot(p,p)-l1*l1-l2*l2)/(2*l1*l2);if(c< -1-1e-12||c>1+1e-12||norm(p)<1e-12)return null;const q2=sign*acos(max(-1,min(1,c)));return [atan2(p[0],-p[1])-atan2(l2*sin(q2),l1+l2*cos(q2)),q2]}
function solve(A,b){let T=A.map((r,i)=>[...r,b[i]]),n=b.length;for(let i=0;i<n;i++){let k=i;for(let j=i+1;j<n;j++)if(abs(T[j][i])>abs(T[k][i]))k=j;if(abs(T[k][i])<1e-10)return null;[T[i],T[k]]=[T[k],T[i]];for(let j=i+1;j<n;j++){let s=T[j][i]/T[i][i];for(let l=i;l<=n;l++)T[j][l]-=s*T[i][l]}}let x=Array(n).fill(0);for(let i=n-1;i>=0;i--)x[i]=(T[i][n]-dot(T[i].slice(i+1,n),x.slice(i+1)))/T[i][i];return x}
// Minimum squared normal load, equality total force and two first moments. enumerate nonzero contacts.
function loads(x,y,F){let A=[feet.map(()=>1),feet.map(p=>p[0]),feet.map(p=>p[1])],rhs=[F,F*x,F*y],best=null;
for(let mask=1;mask<16;mask++){let ids=feet.map((_,i)=>i).filter(i=>mask&(1<<i));let B=A.map(r=>ids.map(i=>r[i]));let lam=solve(B.map(r=>B.map(s=>dot(r,s))),rhs);if(!lam)continue;let v=mv(tr(B),lam);if(v.some(x=>x< -1e-9))continue;let z=[0,0,0,0];ids.forEach((i,j)=>z[i]=v[j]);if(norm(sub(mv(A,z),rhs))>1e-8)continue;let val=dot(z,z);if(!best||val<best.val)best={z,val}}
return best?.z??null}
const lip=(x,v,p,t)=>[p+(x-p)*cosh(w*t)+v/w*sinh(w*t),(x-p)*w*sinh(w*t)+v*cosh(w*t)];
let seed=6025;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},vec=(n,k)=>Array.from({length:n},()=>k*(2*rnd()-1));
const metrics={ik:0,jacobian:0,power:0,normalLoad:0,unilateral:0,centroidalMoment:0,friction:0,lipComposition:0,capture:0};let negative=0;
function rec(k,v){metrics[k]=max(metrics[k],v)}
for(let i=0;i<2000;i++){let q=[...vec(1,1.2),.15+2.7*rnd()],p=fk(q),v=vec(2,1),f=vec(2,20),e=1e-6;for(let s of [-1,1])rec("ik",norm(sub(fk(ik(p,s)),p)));rec("jacobian",norm(sub(sc(sub(fk(add(q,sc(v,e))),fk(sub(q,sc(v,e)))),1/(2*e)),mv(J(q),v))));rec("power",abs(dot(f,mv(J(q),v))-dot(mv(tr(J(q)),f),v)));
const px=(2*rnd()-1)*a*.99,py=(2*rnd()-1)*b*.99,F=m*g,z=loads(px,py,F);assert(z,"load");rec("normalLoad",norm(sub([z.reduce((s,v)=>s+v,0),dot(z,feet.map(p=>p[0])),dot(z,feet.map(p=>p[1]))],[F,F*px,F*py])));rec("unilateral",max(0,...z.map(v=>-v)));
const phi=2*PI*rnd(),eta=mu*.95*rnd(),ax=g*eta*cos(phi),ay=g*eta*sin(phi),c=[px+h*ax/g,py+h*ay/g,h];let total=[0,0,0],moment=[0,0,0];feet.forEach((p,j)=>{const f=[z[j]*ax/g,z[j]*ay/g,z[j]];total=add(total,f);moment=add(moment,cross(sub(p,c),f));rec("friction",max(0,hypot(f[0],f[1])-mu*f[2]))});rec("centroidalMoment",norm(moment));assert(norm(sub(total,[m*ax,m*ay,m*g]))<1e-8,"force");if(!loads(a+.01+.2*rnd(),py,F))negative++;
const [x,u,p0]=vec(3,.3),t=.2*rnd(),r=lip(x,u,p0,t);rec("lipComposition",norm(sub(r,lip(...lip(x,u,p0,t/2),p0,t/2))));const cp=x+u/w;rec("capture",abs(r[0]+r[1]/w-(p0+(cp-p0)*Math.exp(w*t))));
}
for(const [k,v] of Object.entries(metrics))assert(v<1e-7,k+" "+v);assert(negative===2000&&ik([.6,0],1)===null,"negative");
// Exact LIPM with fixed support vs instantaneous step to capture point vs delayed step.
const init=[0,.55],cp=init[0]+init[1]/w,delay=.12,delayed=lip(...init,0,delay),cpDelayed=delayed[0]+delayed[1]/w;
const modes=[{id:"fixed",at:Infinity,p:0},{id:"capture",at:0,p:cp},{id:"delayed",at:delay,p:cpDelayed},{id:"limited",at:delay,p:.15}];
const rows=["t,fixed_x,fixed_v,capture_x,capture_v,delayed_x,delayed_v,limited_x,limited_v"],state=(mode,t)=>t<mode.at?lip(...init,0,t):lip(...lip(...init,0,mode.at),mode.p,t-mode.at);
for(let i=0;i<=200;i++){let t=i*.005;rows.push([t,...modes.flatMap(mode=>state(mode,t))].join(","))}
const final=Object.fromEntries(modes.map(mode=>[mode.id,state(mode,1)]));assert(abs(final.capture[1])<.004&&abs(final.delayed[1])<.012&&final.limited[1]>.5,"capture");
const forceRows=["x,fl,fr,rl,rr"];for(let i=0;i<=100;i++){let x=-a*.99+2*a*.99*i/100;forceRows.push([x,...loads(x,.07,m*g)].join(","))}
return {report:{status:"PASS",sets:2000,metrics,outsideRejected:negative,geometry:{l1,l2,m,g,h,w,a,b,mu},capture:{initial:init,cp,delay,cpDelayed,final},rows:{capture:201,loads:101}},captureCSV:rows.join("\n")+"\n",loadsCSV:forceRows.join("\n")+"\n"}
}
const fs=require('node:fs'),path=require('node:path');const r=experiment();console.log(JSON.stringify(r.report,null,2));const dest=path.join(__dirname,'../data');fs.mkdirSync(dest,{recursive:true});fs.writeFileSync(path.join(dest,'ch25_capture.csv'),r.captureCSV);fs.writeFileSync(path.join(dest,'ch25_loads.csv'),r.loadsCSV);

// UYM-006 ch18: symmetric jerk-limited motion and natural splines.
function experiment(params){
const {abs,sqrt,cbrt,cos,sin,PI,hypot,max,min}=Math;
const assert=(b,m)=>{if(!b)throw Error(m)},dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),sc=(a,k)=>a.map(x=>x*k),norm=a=>hypot(...a),mv=(A,v)=>A.map(r=>dot(r,v));
function profile(L,V,A,J){
assert([L,V,A,J].every(x=>Number.isFinite(x)&&x>0),"positive finite input");
let tj=min(A/J,sqrt(V/J)),ta=max(0,V/(J*tj)-tj),tv=0,mode;
const critical=V*(2*tj+ta);
if(L>=critical){tv=(L-critical)/V;mode=ta>1e-12?"speed-accel":"speed-only"}
else if(L<=2*J*(A/J)**3){tj=cbrt(L/(2*J));ta=0;mode="jerk-only"}
else{tj=A/J;ta=(-3*tj+sqrt(tj*tj+4*L/A))/2;mode="accel-only"}
const durations=[tj,ta,tj,tv,tj,ta,tj],jerks=[J,0,-J,0,-J,0,J],states=[[0,0,0]],times=[0];
for(let i=0;i<7;i++){states.push(advance(states[i],jerks[i],durations[i]));times.push(times[i]+durations[i])}
return {L,V,A,J,tj,ta,tv,mode,durations,jerks,states,times,T:times[7]};
}
function advance([x,v,a],j,t){return [x+v*t+a*t*t/2+j*t**3/6,v+a*t+j*t*t/2,a+j*t]}
function at(p,t){if(t<=0)return [0,0,0,p.J];if(t>=p.T)return [p.L,0,0,0];for(let i=0;i<7;i++){if(t<p.times[i+1])return [...advance(p.states[i],p.jerks[i],t-p.times[i]),p.jerks[i]]}throw Error("phase")}
function poly(c,u,d=0){let s=0;for(let k=d;k<c.length;k++){let a=c[k];for(let i=0;i<d;i++)a*=k-i;s+=a*u**(k-d)}return s}
const coeffs=[[0,0,3,-2],[0,0,0,10,-15,6],[0,0,0,0,35,-84,70,-20]];
function spline(t,y){
const n=t.length;assert(n===y.length&&n>=2&&t.every((x,i)=>Number.isFinite(x)&&(i===0||x>t[i-1]))&&y.every(Number.isFinite),"spline knots");
const h=t.slice(1).map((x,i)=>x-t[i]),d=h.map((x,i)=>(y[i+1]-y[i])/x),lo=Array(n).fill(0),di=Array(n).fill(1),up=Array(n).fill(0),rhs=Array(n).fill(0);
for(let i=1;i<n-1;i++){lo[i]=h[i-1];di[i]=2*(h[i-1]+h[i]);up[i]=h[i];rhs[i]=6*(d[i]-d[i-1])}
for(let i=1;i<n;i++){const f=lo[i]/di[i-1];di[i]-=f*up[i-1];rhs[i]-=f*rhs[i-1]}
const m=Array(n).fill(0);for(let i=n-1;i>=0;i--)m[i]=(rhs[i]-(i+1<n?up[i]*m[i+1]:0))/di[i];
return h.map((h,i)=>[y[i],d[i]-h*(2*m[i]+m[i+1])/6,m[i]/2,(m[i+1]-m[i])/(6*h)]);
}
let seed=6018;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},logRange=(l,h)=>Math.exp(Math.log(l)+rnd()*Math.log(h/l));
const metrics={endpoint:0,speedViolation:0,accViolation:0,monotonicViolation:0,phaseContinuity:0,splineKnot:0,splineC2:0,splineNatural:0,polynomialEndpoint:0};const rec=(k,v)=>metrics[k]=max(metrics[k],v),modes={};
for(let k=0;k<2000;k++){
const p=profile(logRange(.001,10),logRange(.05,5),logRange(.1,20),logRange(.5,100));modes[p.mode]=(modes[p.mode]||0)+1;
rec("endpoint",norm(sub(p.states[7],[p.L,0,0])));for(const [x,v,a] of p.states){rec("speedViolation",max(0,abs(v)-p.V));rec("accViolation",max(0,abs(a)-p.A));rec("monotonicViolation",max(0,-v,-x,x-p.L))}
for(let i=1;i<7;i++){const t=p.times[i];if(p.durations[i]>0)rec("phaseContinuity",norm(sub(at(p,t).slice(0,3),p.states[i])))}
const t=[0,.2+rnd(),1.5+rnd(),3+rnd(),5+rnd()],y=t.map(()=>2*rnd()-1),c=spline(t,y);for(let i=0;i<c.length;i++){const h=t[i+1]-t[i];rec("splineKnot",max(abs(poly(c[i],0)-y[i]),abs(poly(c[i],h)-y[i+1])));if(i+1<c.length)for(let d=0;d<=2;d++)rec("splineC2",abs(poly(c[i],h,d)-poly(c[i+1],0,d)))}rec("splineNatural",max(abs(poly(c[0],0,2)),abs(poly(c.at(-1),t.at(-1)-t.at(-2),2))));
}
coeffs.forEach((c,i)=>{rec("polynomialEndpoint",max(abs(poly(c,0)),abs(poly(c,1)-1)));for(let d=1;d<=i+1;d++)rec("polynomialEndpoint",max(abs(poly(c,0,d)),abs(poly(c,1,d))))});
for(const [k,v] of Object.entries(metrics))assert(v<1e-8,k+" "+v);assert(Object.keys(modes).length===4,"all modes");
const p=profile(1,min(...params.joint_speed_limit_rad_s.map((v,i)=>v/[1,.6][i])),2,10),q0=[-1.2,.4],dq=[1,.6];
const [l1,l2]=params.links,a=l1.length_m,m1=l1.mass_kg,m2=l2.mass_kg,c1=l1.com_m[0],c2=l2.com_m[0],I1=l1.inertia_com_kg_m2[2][2],I2=l2.inertia_com_kg_m2[2][2],g=-params.gravity_world_m_s2[1],A=I1+I2+m1*c1*c1+m2*(a*a+c2*c2),B=m2*a*c2,D=I2+m2*c2*c2;
const M=q=>[[A+2*B*cos(q[1]),D+B*cos(q[1])],[D+B*cos(q[1]),D]],G=q=>[g*((m1*c1+m2*a)*cos(q[0])+m2*c2*cos(q[0]+q[1])),g*m2*c2*cos(q[0]+q[1])],bias=(q,v)=>[-B*sin(q[1])*(2*v[0]*v[1]+v[1]**2),B*sin(q[1])*v[0]**2];
const vmax=sc(dq,p.J*p.tj*(p.tj+p.ta)),amax=sc(dq,p.J*p.tj),jmax=sc(dq,p.J),tauBound=add([g*(m1*c1+m2*a+m2*c2),g*m2*c2],add(mv([[A+2*B,D+B],[D+B,D]],amax),[B*(2*vmax[0]*vmax[1]+vmax[1]**2),B*vmax[0]**2]));
const rows=["t,s,v,a,j,q1,q2,tau1,tau2"],peak=[0,0];for(let k=0;k<=1000;k++){const t=p.T*k/1000,[s,v,acc,j]=at(p,t),q=add(q0,sc(dq,s)),qd=sc(dq,v),qdd=sc(dq,acc),tau=add(add(mv(M(q),qdd),bias(q,qd)),G(q));tau.forEach((x,i)=>peak[i]=max(peak[i],abs(x)));if(k%5===0)rows.push([t,s,v,acc,j,...q,...tau].join(","))}
assert(tauBound[0]<8&&tauBound[1]<2&&peak.every((v,i)=>v<=tauBound[i]),"2R torque");
const polys=["u,cubic_v,quintic_v,septic_v,cubic_a,quintic_a,septic_a,cubic_j,quintic_j,septic_j"];for(let k=0;k<=200;k++){const u=k/200;polys.push([u,...[1,2,3].flatMap(d=>coeffs.map(c=>poly(c,u,d)))].join(","))}
const knots=[0,1,2,3],ys=[0,1,1,0],cs=spline(knots,ys);let overshoot=0;const sr=["t,q,v,a,j"];for(let i=0;i<=300;i++){const t=i/100,k=min(2,Math.floor(t)),u=t-knots[k],v=poly(cs[k],u);overshoot=max(overshoot,v-1);sr.push([t,...[0,1,2,3].map(d=>poly(cs[k],u,d))].join(","))}
assert(overshoot>.1,"spline overshoot negative control");
// Undamped base-excited oscillator, residual amplitude = |Fourier integral of acceleration| / omega.
// Compare trapezoid stretched to equal duration; use exact integrals of piecewise constant accel/jerk.
function integral(phases,w){let t=0,re=0,im=0;for(const [dt,k] of phases){re+=k*(sin(w*(t+dt))-sin(w*t))/w;im+=k*(cos(w*(t+dt))-cos(w*t))/w;t+=dt}return hypot(re,im)}
const stretch=p.T/1.5,trap=[[.5*stretch,2/stretch**2],[.5*stretch,0],[.5*stretch,-2/stretch**2]],sph=p.durations.map((dt,i)=>[dt,p.jerks[i]]),freq=["hz,trapezoid,s_curve"];let better=0,worse=0;for(let k=1;k<=200;k++){const f=k/5,w=2*PI*f,rt=integral(trap,w)/w,rs=integral(sph,w)/w**2;if(rs<rt)better++;else worse++;freq.push([f,rt,rs].join(","))}
const w0=sqrt(80*(1/.008+1/.024));const vibration={frequency:w0/(2*PI),trapezoid:integral(trap,w0)/w0,sCurve:integral(sph,w0)/w0**2,better,worse};
return {report:{status:"PASS",sets:2000,metrics,modes,reference:{tj:p.tj,ta:p.ta,tv:p.tv,T:p.T,phaseTimes:p.times,vmax,amax,jmax,tauBound,peak},splineOvershoot:overshoot,vibration,csvRows:{motion:201,polynomials:201,spline:301,vibration:200}},motion:rows.join("\n")+"\n",polynomials:polys.join("\n")+"\n",spline:sr.join("\n")+"\n",vibration:freq.join("\n")+"\n"}
}
const fs=require('node:fs'),path=require('node:path');const params=JSON.parse(fs.readFileSync(path.join(__dirname,'../../case-study/dynamic-model.json'),'utf8'));const r=experiment(params);console.log(JSON.stringify(r.report,null,2));const dest=path.join(__dirname,'../data');fs.mkdirSync(dest,{recursive:true});for(const k of ['motion','polynomials','spline','vibration'])fs.writeFileSync(path.join(dest,'ch18_'+k+'.csv'),r[k]);

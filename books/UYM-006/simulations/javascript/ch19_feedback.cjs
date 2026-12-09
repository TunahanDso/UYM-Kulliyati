// Chapter 19: sampled joint and task control, structural tests.
function experiment(params){
const {sin,cos,PI,abs,hypot,sqrt,max,min}=Math,add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),sc=(a,k)=>a.map(x=>x*k),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=a=>hypot(...a),mv=(A,x)=>A.map(r=>dot(r,x)),tr=A=>A[0].map((_,i)=>A.map(r=>r[i])),clamp=(x,m)=>max(-m,min(m,x)),assert=(x,m)=>{if(!x)throw Error(m)};
const [l1,l2]=params.links,a=l1.length_m,b=l2.length_m,c=l1.com_m[0],d=l2.com_m[0],m=l1.mass_kg,n=l2.mass_kg,g=-params.gravity_world_m_s2[1],A=l1.inertia_com_kg_m2[2][2]+l2.inertia_com_kg_m2[2][2]+m*c*c+n*(a*a+d*d),B=n*a*d,D=l2.inertia_com_kg_m2[2][2]+n*d*d;
const M=q=>[[A+2*B*cos(q[1]),D+B*cos(q[1])],[D+B*cos(q[1]),D]],G=q=>[g*((m*c+n*a)*cos(q[0])+n*d*cos(q[0]+q[1])),g*n*d*cos(q[0]+q[1])],bias=(q,v)=>[-B*sin(q[1])*(2*v[0]*v[1]+v[1]**2),B*sin(q[1])*v[0]**2],fk=q=>[a*cos(q[0])+b*cos(q[0]+q[1]),a*sin(q[0])+b*sin(q[0]+q[1])],J=q=>[[-a*sin(q[0])-b*sin(q[0]+q[1]),-b*sin(q[0]+q[1])],[a*cos(q[0])+b*cos(q[0]+q[1]),b*cos(q[0]+q[1])]];
function solve(K,r){const det=K[0][0]*K[1][1]-K[0][1]*K[1][0];assert(det>1e-12,"SPD");return [(K[1][1]*r[0]-K[0][1]*r[1])/det,(K[0][0]*r[1]-K[1][0]*r[0])/det]}
const kp=[14,7],kd=[3,1.2],ki=[8,4],lim=[8,2],T=2.39,dt=.001,controlDt=.005,duration=5;
function ref(t){const u=min(1,max(0,t/T)),s=u**3*(10-15*u+6*u*u),sd=30*u*u*(1-u)**2/T;return {q:[-1.2+s,.4+.6*s+.15*sin(PI*s)],v:[sd,(.6+.15*PI*cos(PI*s))*sd]}}
function disturbance(t,on){return on&&t>=1.2&&t<2.2?[.25,-.12]:[0,0]}
function command(mode,t,x,z){const q=x.slice(0,2),v=x.slice(2,4),r=ref(t),e=sub(r.q,q),ev=sub(r.v,v);let feedback;
if(mode==="taskPD"){const ep=sub(fk(r.q),fk(q)),vp=sub(mv(J(r.q),r.v),mv(J(q),v));feedback=mv(tr(J(q)),add(sc(ep,110),sc(vp,24)))}
else feedback=e.map((x,i)=>kp[i]*x+kd[i]*ev[i]+(mode==="PID"?ki[i]*z[i]:0));
const raw=add(G(q),feedback),tau=raw.map((x,i)=>clamp(x,lim[i]));return {tau,raw,e}}
function rhs(x,tau,dist){const q=x.slice(0,2),v=x.slice(2,4);return [...v,...solve(M(q),sub(sub(add(tau,dist),bias(q,v)),G(q)))]}
function rk(x,h,tau,d){const a=rhs(x,tau,d),b=rhs(add(x,sc(a,h/2)),tau,d),c=rhs(add(x,sc(b,h/2)),tau,d),e=rhs(add(x,sc(c,h)),tau,d);return add(x,sc(add(add(a,sc(b,2)),add(sc(c,2),e)),h/6))}
function sim(mode,on,step=dt){let x=[-1.24,.47,0,0],z=[0,0],cmd,ssq=0,ssp=0,peakSpeed=[0,0],peakTorque=[0,0],saturation=0,updates=0,rows=[];const stride=Math.round(controlDt/step),N=Math.round(duration/step);for(let k=0;k<=N;k++){const t=k*step,r=ref(t),e=sub(r.q,x.slice(0,2)),ep=sub(fk(r.q),fk(x.slice(0,2)));if(k<N&&k%stride===0){cmd=command(mode,t,x,z);updates++;if(cmd.raw.some((v,i)=>abs(v)>lim[i]))saturation++;if(mode==="PID")z=z.map((v,i)=>v+controlDt*(cmd.e[i]+(cmd.tau[i]-cmd.raw[i])/(.15*ki[i])))}if(k%Math.round(.01/step)===0)rows.push([t,norm(e),norm(ep),...x.slice(0,2),...cmd.tau]);peakSpeed=peakSpeed.map((v,i)=>max(v,abs(x[i+2])));peakTorque=peakTorque.map((v,i)=>max(v,abs(cmd.tau[i])));if(k<N){ssq+=dot(e,e)*step;ssp+=dot(ep,ep)*step;x=rk(x,step,cmd.tau,disturbance(t,on));assert(x.every(Number.isFinite),"finite")}}
return {metrics:{jointRms:sqrt(ssq/duration),tcpRms:sqrt(ssp/duration),finalJoint:norm(sub(ref(duration).q,x.slice(0,2))),finalTcp:norm(sub(fk(ref(duration).q),fk(x.slice(0,2)))),peakSpeed,peakTorque,saturation,updates},x,rows}}
const modes=["jointPD","PID","taskPD"],runs=modes.map(m=>sim(m,true)),nom=modes.map(m=>sim(m,false));const refined=modes.map(m=>sim(m,true,.0005));const convergence=runs.map((r,i)=>norm(sub(r.x,refined[i].x)));assert(convergence.every(x=>x<1e-6),"step convergence");assert(runs.every(r=>r.metrics.peakTorque.every((x,i)=>x<=lim[i])),"clipped torque");
let seed=6019;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},vec=(n,k)=>Array.from({length:n},()=>k*(2*rnd()-1));
let lyapunov=0,taskLyapunov=0,virtual=0,dlsResidual=0;const qd=[-.2,1],pd=fk(qd),h=1e-6;
for(let k=0;k<1500;k++){const q=vec(2,PI),v=vec(2,1),x=[...q,...v],e=sub(q,qd),ep=sub(fk(q),pd),vel=mv(J(q),v),kin=(q,v)=>.5*dot(v,mv(M(q),v));
const V=(x,task)=>{const q=x.slice(0,2),v=x.slice(2),e=task?sub(fk(q),pd):sub(q,qd);return kin(q,v)+.5*(task?110*dot(e,e):dot(e,e.map((v,i)=>v*kp[i])))};
for(const task of [false,true]){const f=task?mv(tr(J(q)),add(sc(ep,-110),sc(vel,-24))):e.map((x,i)=>-kp[i]*x-kd[i]*v[i]),dx=rhs(x,add(G(q),f),[0,0]),dv=(V(add(x,sc(dx,h)),task)-V(sub(x,sc(dx,h)),task))/(2*h),expected=task?-24*dot(vel,vel):-dot(v,v.map((x,i)=>x*kd[i]));if(task)taskLyapunov=max(taskLyapunov,abs(dv-expected));else lyapunov=max(lyapunov,abs(dv-expected))}
const f=vec(2,5);virtual=max(virtual,abs(dot(f,vel)-dot(mv(tr(J(q)),f),v)));
const j=J(q),jt=tr(j),lam=.03,w=vec(2,.2),K=j.map((r,i)=>j.map((s,k)=>dot(r,s)+(i===k?lam*lam:0))),vD=mv(jt,solve(K,w));dlsResidual=max(dlsResidual,norm(add(mv(jt,sub(mv(j,vD),w)),sc(vD,lam*lam))));
}
assert(lyapunov<1e-6&&taskLyapunov<1e-6&&virtual<1e-10&&dlsResidual<1e-10,"structural tests");
function rho(h,kp,kd){const t=2-h*kd-.5*h*h*kp,d=1-h*kd+.5*h*h*kp,disc=t*t-4*d;return disc>=0?max(abs((t+sqrt(disc))/2),abs((t-sqrt(disc))/2)):sqrt(d)}
const discrete=["h,rho"];for(let i=1;i<=200;i++){const h=i*.0025;discrete.push([h,rho(h,16,6)].join(","))}
assert(rho(.01,16,6)<1&&rho(.4,16,6)>1,"sample stability negative control");
const rows=["t,pd_joint,pid_joint,task_joint,pd_tcp,pid_tcp,task_tcp,pd_tau1,pd_tau2,pid_tau1,pid_tau2,task_tau1,task_tau2"];for(let k=0;k<runs[0].rows.length;k++){const r=runs.map(r=>r.rows[k]);rows.push([r[0][0],...r.map(x=>x[1]),...r.map(x=>x[2]),...r.flatMap(x=>x.slice(5,7))].join(","))}
return {report:{status:"PASS",sets:1500,structural:{lyapunov,taskLyapunov,virtual,dlsResidual},settings:{kp,kd,ki,lim,dt,controlDt,T,duration,taskKp:110,taskKd:24,antiWindupTime:.15},disturbed:Object.fromEntries(modes.map((m,i)=>[m,runs[i].metrics])),nominal:Object.fromEntries(modes.map((m,i)=>[m,nom[i].metrics])),convergence,discrete:{rhoAt10ms:rho(.01,16,6),rhoAt400ms:rho(.4,16,6),maxStableStep:1/3},rows:501},tracking:rows.join("\n")+"\n",discrete:discrete.join("\n")+"\n"}
}
const fs=require('node:fs'),path=require('node:path');const params=JSON.parse(fs.readFileSync(path.join(__dirname,'../../case-study/dynamic-model.json'),'utf8'));const r=experiment(params);console.log(JSON.stringify(r.report,null,2));const dest=path.join(__dirname,'../data');fs.mkdirSync(dest,{recursive:true});for(const k of ['tracking','discrete'])fs.writeFileSync(path.join(dest,'ch19_'+k+'.csv'),r[k]);

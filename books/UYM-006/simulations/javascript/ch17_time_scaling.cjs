// UYM-006 ch17: path derivatives and certified conservative quintic time scaling.
function experiment(params){
const {sin,cos,PI,abs,sqrt,hypot,max}=Math;
const assert=(v,m)=>{if(!v)throw Error(m)},dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),sc=(a,k)=>a.map(v=>v*k),mv=(A,x)=>A.map(r=>dot(r,x)),norm=a=>hypot(...a);
const [l1,l2]=params.links,a=l1.length_m,m1=l1.mass_kg,m2=l2.mass_kg,c1=l1.com_m[0],c2=l2.com_m[0],I1=l1.inertia_com_kg_m2[2][2],I2=l2.inertia_com_kg_m2[2][2],g=-params.gravity_world_m_s2[1],A=I1+I2+m1*c1*c1+m2*(a*a+c2*c2),B=m2*a*c2,D=I2+m2*c2*c2;
const M=q=>[[A+2*B*cos(q[1]),D+B*cos(q[1])],[D+B*cos(q[1]),D]],G=q=>[g*((m1*c1+m2*a)*cos(q[0])+m2*c2*cos(q[0]+q[1])),g*m2*c2*cos(q[0]+q[1])],bias=(q,v)=>[-B*sin(q[1])*(2*v[0]*v[1]+v[1]**2),B*sin(q[1])*v[0]**2];
const torque=(q,v,acc)=>add(add(mv(M(q),acc),bias(q,v)),G(q));
const path=s=>({q:[-1.2+s,.4+.6*s+.15*sin(PI*s)],qs:[1,.6+.15*PI*cos(PI*s)],qss:[0,-.15*PI**2*sin(PI*s)],qsss:[0,-.15*PI**3*cos(PI*s)]});
const shape=u=>[u**3*(10-15*u+6*u*u),30*u*u*(1-u)**2,60*u*(1-u)*(1-2*u),60*(1-6*u+6*u*u)];
function evalAt(u,T){const [s,s1,s2,s3]=shape(u),p=path(s),v=sc(p.qs,s1/T),acc=add(sc(p.qss,(s1/T)**2),sc(p.qs,s2/T**2)),jerk=add(add(sc(p.qsss,(s1/T)**3),sc(p.qss,3*s1*s2/T**3)),sc(p.qs,s3/T**3));return {s,q:p.q,v,acc,jerk,tau:torque(p.q,v,acc)}}
const vmax=params.joint_speed_limit_rad_s,alim=[2,2],tlim=[8,2],P=[1,.6+.15*PI],Q=[0,.15*PI**2],R=[0,.15*PI**3],sv=1.875,sa=10/sqrt(3),sj=60,VB=sc(P,sv),AB=add(sc(Q,sv**2),sc(P,sa)),JB=add(add(sc(R,sv**3),sc(Q,3*sv*sa)),sc(P,sj)),GB=[g*(m1*c1+m2*a+m2*c2),g*m2*c2],TB=add(mv([[A+2*B,D+B],[D+B,D]],AB),[B*(2*VB[0]*VB[1]+VB[1]**2),B*VB[0]**2]);
const tv=max(...VB.map((x,i)=>x/vmax[i])),ta=sqrt(max(...AB.map((x,i)=>x/alim[i]))),tt=sqrt(max(...TB.map((x,i)=>x/(tlim[i]-GB[i])))),T=Math.ceil(max(tv,ta,tt)*100)/100;
assert(tlim.every((x,i)=>x>GB[i]),"gravity margin");
const peak={v:[0,0],acc:[0,0],jerk:[0,0],tau:[0,0]},rows=["t,s,q1,q2,dq1,dq2,ddq1,ddq2,tau1,tau2"];for(let k=0;k<=1000;k++){const u=k/1000,p=evalAt(u,T);for(const name of Object.keys(peak))peak[name]=peak[name].map((x,i)=>max(x,abs(p[name][i])));if(k%5===0)rows.push([u*T,p.s,...p.q,...p.v,...p.acc,...p.tau].join(","))}
assert(peak.v.every((x,i)=>x<=vmax[i])&&peak.acc.every((x,i)=>x<=alim[i])&&peak.tau.every((x,i)=>x<=tlim[i]),"limits");
assert(norm(evalAt(0,T).v)+norm(evalAt(1,T).v)+norm(evalAt(0,T).acc)+norm(evalAt(1,T).acc)<1e-12,"endpoints");
let seed=6017;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
const metrics={pathDerivative:0,velocity:0,acceleration:0,jerk:0,torqueAffine:0,energyPower:0};const rec=(k,x)=>metrics[k]=max(metrics[k],x);
const energy=(q,v)=>.5*dot(v,mv(M(q),v))+g*((m1*c1+m2*a)*sin(q[0])+m2*c2*sin(q[0]+q[1]));
for(let k=0;k<1500;k++){const u=.001+.998*rnd(),s=rnd(),h=1e-5,p=evalAt(u,T),plus=evalAt(u+h/T,T),minus=evalAt(u-h/T,T);rec("pathDerivative",norm(sub(sc(sub(path(s+h).q,path(s-h).q),1/(2*h)),path(s).qs)));rec("velocity",norm(sub(sc(sub(plus.q,minus.q),1/(2*h)),p.v)));rec("acceleration",norm(sub(sc(sub(plus.v,minus.v),1/(2*h)),p.acc)));rec("jerk",norm(sub(sc(sub(plus.acc,minus.acc),1/(2*h)),p.jerk)));const P=path(s),x=rnd(),y=4*rnd()-2,v=sc(P.qs,sqrt(x)),ac=add(sc(P.qss,x),sc(P.qs,y)),aa=mv(M(P.q),P.qs),bb=add(mv(M(P.q),P.qss),bias(P.q,P.qs));rec("torqueAffine",norm(sub(torque(P.q,v,ac),add(add(sc(aa,y),sc(bb,x)),G(P.q)))));rec("energyPower",abs((energy(plus.q,plus.v)-energy(minus.q,minus.v))/(2*h)-dot(p.tau,p.v)))}
for(const [k,v] of Object.entries(metrics))assert(v<1e-7,k+" "+v);
// Exact scalar straight path profile, speed/acceleration constraints only.
const d=[1,.6],V=Math.min(...vmax.map((v,i)=>v/abs(d[i]))),acc=Math.min(...alim.map((v,i)=>v/abs(d[i]))),ramp=Math.min(V/acc,sqrt(1/acc)),cruise=Math.max(0,(1-acc*ramp*ramp)/(acc*ramp)),duration=2*ramp+cruise;
function trap(t){if(t<=ramp)return [.5*acc*t*t,acc*t,acc];if(t<=ramp+cruise)return [.5*acc*ramp*ramp+acc*ramp*(t-ramp),acc*ramp,0];const rem=duration-t;return [1-.5*acc*rem*rem,acc*rem,-acc]}
const trrows=["t,s,sdot,sddot"];for(let k=0;k<=200;k++){const t=k*duration/200;trrows.push([t,...trap(t)].join(","))}
assert(abs(trap(duration)[0]-1)<1e-12&&abs(trap(duration)[1])<1e-12,"trap end");
return {report:{status:"PASS",randomSets:1500,metrics,durationBounds:{velocity:tv,acceleration:ta,torque:tt},duration:T,continuousBounds:{v:sc(VB,1/T),acc:sc(AB,1/T**2),jerk:sc(JB,1/T**3),tau:add(GB,sc(TB,1/T**2))},peak,limits:{v:vmax,acc:alim,tau:tlim},straight:{V,acc,ramp,cruise,duration},csvRows:{curved:201,straight:201}},curved:rows.join("\n")+"\n",straight:trrows.join("\n")+"\n"}
}
const fs=require('node:fs'),path=require('node:path');const params=JSON.parse(fs.readFileSync(path.join(__dirname,'../../case-study/dynamic-model.json'),'utf8'));const r=experiment(params);console.log(JSON.stringify(r.report,null,2));const dest=path.join(__dirname,'../data');fs.mkdirSync(dest,{recursive:true});for(const k of ['curved','straight'])fs.writeFileSync(path.join(dest,'ch17_'+k+'.csv'),r[k]);

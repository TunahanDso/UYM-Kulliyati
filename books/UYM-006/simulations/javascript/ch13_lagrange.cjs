// UYM-006 ch13: Lagrange dynamics, energy and integrator regression.
function experiment(params){
const {sin,cos,PI,hypot,abs,sqrt,log}=Math;
const assert=(x,m)=>{if(!x)throw Error(m)},add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),sc=(a,k)=>a.map(v=>v*k),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),norm=a=>hypot(...a),mv=(A,x)=>A.map(r=>dot(r,x)),tr=A=>A[0].map((_,i)=>A.map(r=>r[i])),cross=(a,b)=>a[0]*b[1]-a[1]*b[0],e=t=>[cos(t),sin(t)],ep=t=>[-sin(t),cos(t)];
assert(params.units==="SI"&&params.payload_kg===0,"reference parameter model");
const [l1,l2]=params.links,a=l1.length_m,m1=l1.mass_kg,m2=l2.mass_kg,c1=l1.com_m[0],c2=l2.com_m[0],I1=l1.inertia_com_kg_m2[2][2],I2=l2.inertia_com_kg_m2[2][2],g=-params.gravity_world_m_s2[1],A=I1+I2+m1*c1*c1+m2*(a*a+c2*c2),B=m2*a*c2,D=I2+m2*c2*c2;
const M=q=>[[A+2*B*cos(q[1]),D+B*cos(q[1])],[D+B*cos(q[1]),D]];
const C=(q,v)=>{const h=B*sin(q[1]);return [[-h*v[1],-h*(v[0]+v[1])],[h*v[0],0]]};
const G=q=>[g*((m1*c1+m2*a)*cos(q[0])+m2*c2*cos(q[0]+q[1])),g*m2*c2*cos(q[0]+q[1])];
const U=q=>g*((m1*c1+m2*a)*sin(q[0])+m2*c2*sin(q[0]+q[1]));
const E=x=>.5*dot(x.slice(2,4),mv(M(x.slice(0,2)),x.slice(2,4)))+U(x.slice(0,2));
function solve(K,r){const d=K[0][0]*K[1][1]-K[0][1]*K[1][0];assert(d>0&&Number.isFinite(d),"mass matrix");return [(K[1][1]*r[0]-K[0][1]*r[1])/d,(K[0][0]*r[1]-K[1][0]*r[0])/d]}
const inv=(q,v,d)=>add(add(mv(M(q),d),mv(C(q,v),v)),G(q));
const forward=(q,v,tau)=>solve(M(q),sub(sub(tau,mv(C(q,v),v)),G(q)));
function newton(q,v,d){const t=q[0],s=t+q[1],w=v[0]+v[1],al=d[0]+d[1],p1=sc(e(t),c1),r2=sc(e(s),c2),p2=add(sc(e(t),a),r2),acc1=sc(sub(sc(ep(t),d[0]),sc(e(t),v[0]**2)),c1),acc2=add(sc(sub(sc(ep(t),d[0]),sc(e(t),v[0]**2)),a),sc(sub(sc(ep(s),al),sc(e(s),w*w)),c2)),f1=sc(add(acc1,[0,g]),m1),f2=sc(add(acc2,[0,g]),m2);return [cross(p1,f1)+cross(p2,f2)+I1*d[0]+I2*al,cross(r2,f2)+I2*al]}
let seed=6013;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},vec=(n,k)=>Array.from({length:n},()=>k*(2*rnd()-1));
const metrics={newton:0,roundtrip:0,christoffel:0,antisymmetry:0,energyPower:0,potentialGradient:0,externalPower:0};const rec=(k,x)=>metrics[k]=Math.max(metrics[k],x);
for(let i=0;i<2000;i++){const q=vec(2,PI),v=vec(2,2),d=vec(2,3),tau=inv(q,v,d),K=M(q),c=C(q,v),h=1e-5;
rec("newton",norm(sub(tau,newton(q,v,d))));rec("roundtrip",norm(sub(forward(q,v,tau),d)));
const diff=q.map((_,k)=>{const p=q.slice(),m=q.slice();p[k]+=h;m[k]-=h;const ap=M(p),am=M(m);return ap.map((r,i)=>sc(sub(r,am[i]),1/(2*h)))});
const cc=K.map((r,i)=>r.map((_,j)=>v.reduce((s,vk,k)=>s+.5*(diff[k][i][j]+diff[j][i][k]-diff[i][j][k])*vk,0)));
rec("christoffel",Math.max(...c.flatMap((r,i)=>sub(r,cc[i]).map(abs))));
const md=K.map((r,i)=>r.map((_,j)=>diff.reduce((s,D,k)=>s+D[i][j]*v[k],0)));rec("antisymmetry",Math.max(...md.flatMap((r,i)=>r.map((x,j)=>abs(x-c[i][j]-c[j][i])))));
const xp=[...add(q,sc(v,h)),...add(v,sc(d,h))],xm=[...sub(q,sc(v,h)),...sub(v,sc(d,h))];rec("energyPower",abs((E(xp)-E(xm))/(2*h)-dot(v,tau)));
const grad=q.map((_,k)=>{const p=q.slice(),m=q.slice();p[k]+=h;m[k]-=h;return(U(p)-U(m))/(2*h)});rec("potentialGradient",norm(sub(G(q),grad)));
const J=tr([add(sc(ep(q[0]),a),sc(ep(q[0]+q[1]),l2.length_m)),sc(ep(q[0]+q[1]),l2.length_m)]),F=vec(2,5);rec("externalPower",abs(dot(F,mv(J,v))-dot(mv(tr(J),F),v)));
}
for(const [k,v] of Object.entries(metrics))assert(v<(["christoffel","antisymmetry","energyPower","potentialGradient"].includes(k)?1e-7:1e-10),k+" "+v);
const refTau=inv([0,PI/2],[.5,-.2],[.1,.3]);assert(norm(sub(refTau,[5.53008,.0216]))<1e-12,"reference torque");
function f(t,x,forced){const q=x.slice(0,2),v=x.slice(2,4),tau=forced?[.15*sin(2*t),.08*cos(3*t)]:[0,0],loss=forced?[.04*v[0],.02*v[1]]:[0,0],net=sub(tau,loss);return [...v,...forward(q,v,net),dot(net,v)]}
function step(method,t,x,h,forced){const k1=f(t,x,forced);if(method==="euler")return add(x,sc(k1,h));if(method==="velocity_first"){const v=add(x.slice(2,4),sc(k1.slice(2,4),h));return [...add(x.slice(0,2),sc(v,h)),...v,x[4]+h*k1[4]]}const k2=f(t+h/2,add(x,sc(k1,h/2)),forced),k3=f(t+h/2,add(x,sc(k2,h/2)),forced),k4=f(t+h,add(x,sc(k3,h)),forced);return add(x,sc(add(add(k1,sc(k2,2)),add(sc(k3,2),k4)),h/6))}
const initial=[-1.2,.35,.1,-.15,0];
function sim(method,h,forced=false){let x=initial.slice(),maxEnergy=0,maxBalance=0,peakSpeed=0,rows=[];const count=Math.round(2/h),E0=E(x);for(let i=0;i<=count;i++){const delta=E(x)-E0;maxEnergy=Math.max(maxEnergy,abs(delta));maxBalance=Math.max(maxBalance,abs(delta-x[4]));peakSpeed=Math.max(peakSpeed,...x.slice(2,4).map(abs));rows.push([i*h,abs(delta),delta-x[4]]);if(i<count)x=step(method,i*h,x,h,forced);assert(x.every(Number.isFinite),"finite integration")}return {x,maxEnergy,maxBalance,peakSpeed,rows}}
const methods=["euler","velocity_first","rk4"],ref=sim("rk4",.000125),sizes=[.02,.01,.005,.0025,.00125],results=[],conv=["dt,euler,velocity_first,rk4"];
for(const h of sizes){const runs=methods.map(m=>sim(m,h));const errors=runs.map(s=>norm(sub(s.x.slice(0,4),ref.x.slice(0,4))));results.push({dt:h,errors,energy:runs.map(s=>s.maxEnergy)});conv.push([h,...errors].join(","))}
const slopes=methods.map((_,j)=>log(results[2].errors[j]/results[3].errors[j])/log(2));assert(slopes[0]>.6&&slopes[0]<1.5&&slopes[1]>.6&&slopes[1]<1.5&&slopes[2]>3.5&&slopes[2]<4.5,"convergence "+slopes);
const free=methods.map(m=>sim(m,.01)),forced=sim("rk4",.005,true);assert(free[2].maxEnergy<1e-5&&forced.maxBalance<1e-6,"energy balance");
const energyRows=["t,euler,velocity_first,rk4"];for(let i=0;i<free[0].rows.length;i++)energyRows.push([free[0].rows[i][0],...free.map(r=>Math.max(1e-15,r.rows[i][1]))].join(","));
const pendPeriod=2*PI*sqrt(2*a/(3*g));let p=[.01,0],prev=p[0],crossings=[];const pendF=x=>[x[1],-3*g/(2*a)*sin(x[0])],dt=.0005;for(let i=0;i<12000;i++){const k1=pendF(p),k2=pendF(add(p,sc(k1,dt/2))),k3=pendF(add(p,sc(k2,dt/2))),k4=pendF(add(p,sc(k3,dt)));p=add(p,sc(add(add(k1,sc(k2,2)),add(sc(k3,2),k4)),dt/6));if(prev>0&&p[0]<=0)crossings.push(i*dt+dt*prev/(prev-p[0]));prev=p[0]}
const period=(crossings.at(-1)-crossings[0])/(crossings.length-1);assert(abs(period-pendPeriod)/pendPeriod<1e-4,"pendulum period");
return {report:{status:"PASS",randomSets:2000,metrics,refTau,freeDt:.01,freeEnergyMax:free.map(s=>s.maxEnergy),freePeakSpeed:free.map(s=>s.peakSpeed),forcedDt:.005,forcedBalanceMax:forced.maxBalance,forcedFinalWork:forced.x[4],refDt:.000125,convergence:results,observedOrders:slopes,pendulum:{smallAnglePeriod:pendPeriod,measuredPeriod:period},energyRows:energyRows.length-1,convergenceRows:results.length},energy:energyRows.join("\n")+"\n",conv:conv.join("\n")+"\n"}
}
const fs=require('node:fs'),path=require('node:path');
const params=JSON.parse(fs.readFileSync(path.join(__dirname,'../../case-study/dynamic-model.json'),'utf8'));
const {report,energy,conv}=experiment(params);console.log(JSON.stringify(report,null,2));
const dest=path.join(__dirname,'../data');fs.mkdirSync(dest,{recursive:true});fs.writeFileSync(path.join(dest,'ch13_energy.csv'),energy);fs.writeFileSync(path.join(dest,'ch13_convergence.csv'),conv);

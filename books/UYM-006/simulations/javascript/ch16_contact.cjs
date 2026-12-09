// UYM-006 chapter 16: constraints, impacts, friction and penalty contact.
function experiment(params){
const {sin,cos,abs,sqrt,hypot,PI}=Math;
const assert=(x,m)=>{if(!x)throw Error(m)},dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),sc=(a,k)=>a.map(x=>x*k),norm=a=>hypot(...a),mv=(A,v)=>A.map(r=>dot(r,v)),tr=A=>A[0].map((_,i)=>A.map(r=>r[i]));
const [l1,l2]=params.links,a=l1.length_m,b=l2.length_m,c=l1.com_m[0],d=l2.com_m[0],m=l1.mass_kg,n=l2.mass_kg,g=-params.gravity_world_m_s2[1],A=l1.inertia_com_kg_m2[2][2]+l2.inertia_com_kg_m2[2][2]+m*c*c+n*(a*a+d*d),B=n*a*d,D=l2.inertia_com_kg_m2[2][2]+n*d*d;
const M=q=>[[A+2*B*cos(q[1]),D+B*cos(q[1])],[D+B*cos(q[1]),D]];
const G=q=>[g*((m*c+n*a)*cos(q[0])+n*d*cos(q[0]+q[1])),g*n*d*cos(q[0]+q[1])];
const bias=(q,v)=>[-B*sin(q[1])*(2*v[0]*v[1]+v[1]**2),B*sin(q[1])*v[0]**2];
const J=q=>[[-a*sin(q[0])-b*sin(q[0]+q[1]),-b*sin(q[0]+q[1])],[a*cos(q[0])+b*cos(q[0]+q[1]),b*cos(q[0]+q[1])]];
const pos=q=>[a*cos(q[0])+b*cos(q[0]+q[1]),a*sin(q[0])+b*sin(q[0]+q[1])];
const jdotv=(q,v)=>[-a*cos(q[0])*v[0]**2-b*cos(q[0]+q[1])*(v[0]+v[1])**2,-a*sin(q[0])*v[0]**2-b*sin(q[0]+q[1])*(v[0]+v[1])**2];
function solve(A,b){const n=b.length,T=A.map((r,i)=>[...r,b[i]]);for(let i=0;i<n;i++){let k=i;for(let j=i+1;j<n;j++)if(abs(T[j][i])>abs(T[k][i]))k=j;if(abs(T[k][i])<1e-12)throw Error("singular");[T[i],T[k]]=[T[k],T[i]];for(let j=i+1;j<n;j++){const r=T[j][i]/T[i][i];for(let l=i;l<=n;l++)T[j][l]-=r*T[i][l]}}const x=Array(n).fill(0);for(let i=n-1;i>=0;i--)x[i]=(T[i][n]-dot(T[i].slice(i+1,n),x.slice(i+1)))/T[i][i];return x}
const kinetic=(K,v)=>.5*dot(v,mv(K,v));
let seed=6016;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296},vec=(n,k)=>Array.from({length:n},()=>k*(2*rnd()-1));
const metrics={kktAgreement:0,constraintAcceleration:0,dynamicResidual:0,jdotvFD:0,normalComplementarity:0,impulseMomentum:0,restitution:0,impactEnergy:0,frictionConeViolation:0,frictionNormalResidual:0,frictionEnergyIncrease:0,frictionSlipSignViolation:0,multiComplementarity:0};const rec=(k,v)=>metrics[k]=Math.max(metrics[k],v);
let active=0,separated=0,stick=0,slide=0,multiActive=0;
for(let k=0;k<2000;k++){
const q=vec(2,PI),K=M(q),[jt,jn]=J(q),r=norm(jn);if(r<.03)continue;
const v=sc([-jn[1],jn[0]],rnd()/r),h=1e-5,c0=jdotv(q,v)[1],force=sub(sub(vec(2,4),bias(q,v)),G(q)),a0=solve(K,force),z=solve(K,jn),W=dot(jn,z),lam=-(dot(jn,a0)+c0)/W,acc=add(a0,sc(z,lam));
const kkt=solve([...K.map((row,i)=>[...row,-jn[i]]),[...jn,0]],[...force,-c0]);rec("kktAgreement",norm(sub([...acc,lam],kkt)));rec("constraintAcceleration",abs(dot(jn,acc)+c0));rec("dynamicResidual",norm(sub(mv(K,acc),add(force,sc(jn,lam)))));
const jp=J(add(q,sc(v,h)))[1],jm=J(sub(q,sc(v,h)))[1];rec("jdotvFD",abs(dot(sc(sub(jp,jm),1/(2*h)),v)-c0));
const lf=Math.max(0,lam),af=add(a0,sc(z,lf)),an=dot(jn,af)+c0;rec("normalComplementarity",Math.max(0,-an,abs(lf*an)));if(lf>0)active++;else separated++;
const pre=add(v,sc(jn,-(.05+.3*rnd())/dot(jn,jn))),vn=dot(jn,pre),e=rnd(),p=-(1+e)*vn/W,post=add(pre,sc(z,p));rec("impulseMomentum",norm(sub(mv(K,sub(post,pre)),sc(jn,p))));rec("restitution",abs(dot(jn,post)+e*vn));rec("impactEnergy",abs(kinetic(K,post)-kinetic(K,pre)+.5*(1-e*e)*vn*vn/W));
// Perfectly inelastic 2D impact, exact single-contact stick/slip candidate.
if(abs(jn[0]*jt[1]-jn[1]*jt[0])>.015){
 const zt=solve(K,jt),wnt=dot(jn,zt),wtt=dot(jt,zt),vt=dot(jt,pre),mu=.3,ws=[[W,wnt],[wnt,wtt]],cand=solve(ws,[-vn,-vt]);let sol=null,mode="";
 if(cand[0]>=0&&abs(cand[1])<=mu*cand[0]+1e-12){sol=cand;mode="stick";stick++}
 else for(const sign of [-1,1]){const denom=W-sign*mu*wnt;if(denom<=1e-12)continue;const pn=-vn/denom,pt=-sign*mu*pn,vtp=vt+wnt*pn+wtt*pt;if(sign*vtp>=-1e-10){sol=[pn,pt];mode="slide";slide++;break}}
 assert(sol,"friction solution");const [pn,pt]=sol,vp=add(pre,add(sc(z,pn),sc(zt,pt))),vtp=dot(jt,vp);
 rec("frictionConeViolation",Math.max(0,abs(pt)-mu*pn,-pn));rec("frictionNormalResidual",abs(dot(jn,vp)));rec("frictionEnergyIncrease",Math.max(0,kinetic(K,vp)-kinetic(K,pre)));rec("frictionSlipSignViolation",mode==="slide"?Math.max(0,pt*vtp):abs(vtp));
}
// SPD two-normal LCP via enumeration of four active sets. W generated from independent rows.
const W2=[[1.2,.4],[.4,.8]],r2=vec(2,1);let found=false;for(let mask=0;mask<4;mask++){const ids=[0,1].filter(i=>mask&(1<<i)),p2=[0,0];if(ids.length){const v2=solve(ids.map(i=>ids.map(j=>W2[i][j])),ids.map(i=>-r2[i]));ids.forEach((i,j)=>p2[i]=v2[j])}const z2=add(r2,mv(W2,p2));if([...p2,...z2].every(x=>x>=-1e-10)){rec("multiComplementarity",Math.max(...p2.map((x,i)=>abs(x*z2[i]))));if(mask===3)multiActive++;found=true;break}}assert(found,"LCP");
}
for(const [k,v] of Object.entries(metrics))assert(v<(k==="jdotvFD"?1e-7:1e-8),k+" "+v);
assert(active>0&&separated>0&&stick>0&&slide>0&&multiActive>0,"coverage");
// Exact reference: scalar bouncing mass, event located by quadratic equation, e=0.6, stop after first 4 impacts.
const e=.6,height=.2,v0=0,ballMass=.5,t0=sqrt(2*height/g),vImpact=g*t0,events=[];let time=t0,speed=vImpact;for(let k=1;k<=4;k++){events.push({impact:k,time,pre:-speed,post:e*speed,loss:.5*ballMass*(1-e*e)*speed*speed});speed*=e;time+=2*speed/g}
const impulseRows=["e,post_normal_speed,energy_loss"];for(let i=0;i<=100;i++){const e=i/100;impulseRows.push([e,e*vImpact,.5*ballMass*(1-e*e)*vImpact**2].join(","))}
// Penalty collision in zero gravity, undamped, exact harmonic compression.
const rows=["t,penetration,normal_force,energy_error"];const mass=.5,kp=2000,w=sqrt(kp/mass),vin=.4,T=PI/w;let x=[0,vin],maxErr=0,maxPen=0;const h=T/1000,der=x=>[x[1],-kp*Math.max(x[0],0)/mass];for(let i=0;i<=1000;i++){const E=.5*mass*x[1]**2+.5*kp*Math.max(x[0],0)**2,err=E-.5*mass*vin**2;maxErr=Math.max(maxErr,abs(err));maxPen=Math.max(maxPen,x[0]);if(i%5===0)rows.push([i*h,Math.max(0,x[0]),kp*Math.max(0,x[0]),err].join(","));if(i<1000){const a=der(x),b=der(add(x,sc(a,h/2))),c=der(add(x,sc(b,h/2))),d=der(add(x,sc(c,h)));x=add(x,sc(add(add(a,sc(b,2)),add(sc(c,2),d)),h/6))}}
assert(abs(maxPen-vin/w)<1e-8&&abs(x[1]+vin)<1e-8&&maxErr<1e-8,"penalty");
return {report:{status:"PASS",attemptedSets:2000,acceptedSets:active+separated,metrics,active,separated,stick,slide,multiActive,ball:{mass:ballMass,height,e,events},penalty:{mass,kp,vin,contactDuration:T,peakPenetration:maxPen,peakForce:kp*maxPen,maxEnergyError:maxErr,exitVelocity:x[1],dt:h},csvRows:{restitution:101,penalty:201}},restitution:impulseRows.join("\n")+"\n",penalty:rows.join("\n")+"\n"}
}
const fs=require('node:fs'),path=require('node:path');const params=JSON.parse(fs.readFileSync(path.join(__dirname,'../../case-study/dynamic-model.json'),'utf8'));const r=experiment(params);console.log(JSON.stringify(r.report,null,2));const dest=path.join(__dirname,'../data');fs.mkdirSync(dest,{recursive:true});for(const k of ['restitution','penalty'])fs.writeFileSync(path.join(dest,'ch16_'+k+'.csv'),r[k]);

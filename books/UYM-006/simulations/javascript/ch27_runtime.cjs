// UYM-006 ch27: virtual-time runtime, lease watchdog, fixed-priority analysis.
function experiment(p){
const assert=(v,m)=>{if(!v)throw Error(m)},abs=Math.abs,clamp=(x,l,h)=>Math.max(l,Math.min(h,x)),norm=x=>Math.hypot(...x);
const identity={schema:1,model:p.model,frame:"joint-local-z",unit:"rad,rad/s",epoch:1};
const finite2=x=>Array.isArray(x)&&x.length===2&&x.every(Number.isFinite);
function receiver(kind,age,epoch=1){let last=null,counts={accepted:0,contract:0,nonfinite:0,future:0,stale:0,order:0};return {counts,get last(){return last},accept(m,t){let reason=null;if(!m||m.schema!==1||m.model!==p.model||m.epoch!==epoch||m.frame!=="joint-local-z"||m.unit!==(kind==="state"?"rad,rad/s":kind==="plan"?"rad":"Nm"))reason="contract";else if(!Number.isSafeInteger(m.seq)||m.seq<0||!Number.isSafeInteger(m.stamp)||m.stamp<0||!finite2(m.x)||(kind==="state"&&!finite2(m.v))||(kind==="command"&&(!Number.isSafeInteger(m.until)||m.until<=m.stamp||m.until-m.stamp>20)))reason="nonfinite";else if(m.stamp>t)reason="future";else if(t-m.stamp>age||(kind==="command"&&t>=m.until))reason="stale";else if(last&&(m.seq<=last.seq||m.stamp<last.stamp))reason="order";if(reason){counts[reason]++;return false}last={...m,x:[...m.x],...(kind==="state"?{v:[...m.v]}:{})};counts.accepted++;return true}}}
const [l1,l2]=p.links,g=-p.gravity_world_m_s2[1],a=l1.length_m,m=l1.mass_kg,n=l2.mass_kg,c=l1.com_m[0],d=l2.com_m[0];
function torque(state,plan){const q=state.x,v=state.v,G=[g*((m*c+n*a)*Math.cos(q[0])+n*d*Math.cos(q[0]+q[1])),g*n*d*Math.cos(q[0]+q[1])];return G.map((x,i)=>clamp(x+4*(plan.x[i]-q[i])-.6*v[i],-([8,2][i]),[8,2][i]))}
function run(mode){const state=receiver("state",15),plan=receiver("plan",100),cmd=receiver("command",20);let q=[],rows=["t_ms,state_age_ms,plan_age_ms,command_age_ms,enabled,tau1,tau2,latch"],armed=false,latch=false,trip=null,refused=0,controlSkipped=0,miss=0,maxAge=0,maxTorque=[0,0],sequence=0,planSeq=0,stateSeq=0,commandSeq=0,trace=[],peakQueue=0;
function enqueue(type,m,at){q.push({type,m,at,order:sequence++});peakQueue=Math.max(peakQueue,q.length)}
for(let t=0;t<=1000;t++){
if(t%5===0){const ts=t/1000,packet={...identity,seq:stateSeq++,stamp:t,x:[.2*Math.sin(ts),-.3+.1*Math.cos(2*ts)],v:[.2*Math.cos(ts),-.2*Math.sin(2*ts)]};if(!(mode==="sensorLoss"&&t>=300&&t<450)){let delay=2;if(mode==="reorder"&&t===300)delay=9;enqueue("state",packet,t+delay);if(mode==="reorder"&&t===350)enqueue("state",packet,t+4);if(mode==="invalid"&&t===300){enqueue("state",{...packet,seq:99999,unit:"degree"},t+1);enqueue("state",{...packet,seq:99999,x:[NaN,0]},t+1);enqueue("state",{...packet,seq:99999,stamp:t+100},t+1);enqueue("state",{...packet,seq:99999,epoch:0},t+1)}}}
if(t%50===0)enqueue("plan",{...identity,unit:"rad",seq:planSeq++,stamp:t,x:[.35,-.2]},t);
let due=q.filter(x=>x.at===t).sort((a,b)=>a.order-b.order);q=q.filter(x=>x.at!==t);for(const e of due)({state,plan,command:cmd}[e.type]).accept(e.m,t);
if(t%10===0){const s=state.last,r=plan.last;if(!s||!r||t-s.stamp>15||t-r.stamp>100){controlSkipped++}else if(mode==="deadline"&&t>=300&&t<380){miss++;/* late result discarded */}else{const packet={...identity,unit:"Nm",seq:commandSeq++,stamp:t,until:t+20,x:torque(s,r)};enqueue("command",packet,t+(mode==="commandDelay"&&t>=300&&t<400?35:2));maxAge=Math.max(maxAge,t-s.stamp)}}
const fresh=cmd.last&&t<cmd.last.until;
if(t===15){if(fresh)armed=true;else refused++}
if(armed&&!fresh){armed=false;latch=true;trip=t}
if(t===500&&mode!=="baseline"){if(latch)refused++;/* no automatic rearm */}
const enabled=armed&&!latch&&fresh?1:0,x=enabled?cmd.last.x:[0,0];maxTorque=maxTorque.map((v,i)=>Math.max(v,abs(x[i])));assert(!enabled||t<cmd.last.until,"lease");assert(!latch||!enabled,"latch");assert(abs(x[0])<=8&&abs(x[1])<=2,"torque");trace.push([t,enabled,...x,Number(latch)]);
if(t%5===0)rows.push([t,state.last?t-state.last.stamp:-1,plan.last?t-plan.last.stamp:-1,cmd.last?t-cmd.last.stamp:-1,enabled,...x,Number(latch)].join(","))
}
return {stats:{trip,refused,controlSkipped,miss,maxAge,maxTorque,peakQueue,state:state.counts,plan:plan.counts,command:cmd.counts,enabledTicks:trace.reduce((s,v)=>s+v[1],0)},trace,csv:rows.join("\n")+"\n"}}
const modes=["baseline","reorder","invalid","sensorLoss","deadline","commandDelay"],runs=Object.fromEntries(modes.map(m=>[m,run(m)]));
for(const m of modes)assert(JSON.stringify(runs[m].trace)===JSON.stringify(run(m).trace),"replay "+m);
assert(runs.baseline.stats.trip===null&&runs.reorder.stats.trip===null&&runs.invalid.stats.trip===null,"nominal");
assert(runs.reorder.stats.state.order===2,"order");assert(runs.invalid.stats.state.contract===2&&runs.invalid.stats.state.nonfinite===1&&runs.invalid.stats.state.future===1,"validation");
assert(runs.sensorLoss.stats.trip===330&&runs.deadline.stats.trip===310&&runs.commandDelay.stats.trip===310,"watchdog");assert(runs.commandDelay.stats.command.stale===10,"stale");
function response(tasks){return tasks.map((x,i)=>{let R=x.C,seq=[R];for(let k=0;k<100;k++){let n=x.C+tasks.slice(0,i).reduce((s,y)=>s+Math.ceil(R/y.T)*y.C,0);seq.push(n);if(n===R||n>x.D)return {R:n,pass:n<=x.D,seq};R=n}throw Error("iteration")})}
const tasks=[{name:"guard",T:2,D:2,C:.3},{name:"control",T:5,D:5,C:1.2},{name:"estimator",T:10,D:10,C:2},{name:"planner",T:50,D:50,C:8}],over=tasks.map(x=>({...x,C:x.name==="control"?4.8:x.C})),sched=response(tasks),overload=response(over);assert(sched.every(x=>x.pass)&&overload.some(x=>!x.pass),"RTA");
// Exhaustive integer-tick priority simulation, independent of recurrence, units .1 ms.
function schedule(tasks){let jobs=[],worst=tasks.map(()=>0),miss=0;for(let t=0;t<1000;t++){for(let i=0;i<tasks.length;i++){let a=tasks[i],T=Math.round(a.T*10);if(t%T===0)jobs.push({i,release:t,d:t+Math.round(a.D*10),left:Math.round(a.C*10)})}for(const j of jobs)if(j.d===t&&j.left>0)miss++;jobs.sort((a,b)=>a.i-b.i||a.release-b.release);const j=jobs[0];if(j){j.left--;if(!j.left){worst[j.i]=Math.max(worst[j.i],(t+1-j.release)/10);jobs.shift()}}}return {worst,miss}}
const discrete=schedule(tasks);assert(discrete.miss===0&&discrete.worst.every((r,i)=>r<=sched[i].R+1e-9),"schedule");
const sample=receiver("state",15),msg={...identity,seq:0,stamp:0,x:[0,0],v:[0,0]};assert(sample.accept(msg,0),"copy");msg.x[0]=99;assert(sample.last.x[0]===0,"snapshot alias");
return {report:{status:"PASS",modes:Object.fromEntries(modes.map(m=>[m,runs[m].stats])),durationMs:1000,deterministicReplays:6,schedule:{tasks,util:tasks.reduce((s,x)=>s+x.C/x.T,0),rta:sched,discrete,overload},rows:1206},csv:Object.fromEntries(modes.map(m=>[m,runs[m].csv]))}}
const fs=require('node:fs'),path=require('node:path');const p=JSON.parse(fs.readFileSync(path.join(__dirname,'../../case-study/dynamic-model.json'),'utf8'));const r=experiment(p);console.log(JSON.stringify(r.report,null,2));const dest=path.join(__dirname,'../data');fs.mkdirSync(dest,{recursive:true});for(const [k,v] of Object.entries(r.csv))fs.writeFileSync(path.join(dest,'ch27_'+k+'.csv'),v);

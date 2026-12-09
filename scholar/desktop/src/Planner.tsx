import {useEffect,useState,useRef,useCallback} from "react";
import {invoke} from "@tauri-apps/api/core";
import {CalendarDays,ChevronLeft,ChevronRight,Clock,Play,Pause,RotateCcw,Bell,Check,Trash2,BookOpen} from "lucide-react";
export type Plan={id:number;title:string;due_ms:number;reminder:boolean;done:boolean;notified:boolean};
const fmt=(ms:number)=>new Date(ms).toLocaleString("tr-TR",{dateStyle:"medium",timeStyle:"short"});
const localDay=(d:Date)=>[d.getFullYear(),String(d.getMonth()+1).padStart(2,"0"),String(d.getDate()).padStart(2,"0")].join("-");
export function usePlanner(active:boolean,onExpired:()=>void,accountKey:string){
  const [plans,setPlans]=useState<Plan[]>([]),[error,setError]=useState(""),[busy,setBusy]=useState(false),[now,setNow]=useState(Date.now());
  const queue=useRef<Promise<void>>(Promise.resolve()),generation=useRef(0);
  const [minutes,setMinutes]=useState(25),[remaining,setRemaining]=useState(25*60),[deadline,setDeadline]=useState<number|null>(null),[finished,setFinished]=useState(false);
  const failure=(e:unknown)=>{const s=typeof e==="string"?e:"Takvim işlemi tamamlanamadı.";setError(s);if(s.startsWith("Oturum sona erdi"))onExpired()};
  useEffect(()=>{const g=++generation.current;setPlans([]);setError("");setBusy(false);setDeadline(null);setRemaining(25*60);setMinutes(25);setFinished(false);
    if(!active)return;
    setBusy(true);
    invoke<Plan[]>("load_plans").then(p=>{if(g===generation.current)setPlans(p)}).catch(e=>{if(g===generation.current)failure(e)}).finally(()=>{if(g===generation.current)setBusy(false)});
    return()=>{generation.current++};
  },[active,accountKey]);
  useEffect(()=>{if(!active)return;const t=window.setInterval(()=>setNow(Date.now()),1000);return()=>window.clearInterval(t)},[active]);
  useEffect(()=>{if(deadline===null)return;const n=Math.max(0,Math.ceil((deadline-now)/1000));setRemaining(n);if(n===0){setDeadline(null);setFinished(true)}},[now,deadline]);
  function change(kind:string,id?:number,title?:string,dueMs?:number,reminder?:boolean){
    const g=generation.current;setBusy(true);setError("");
    const task=queue.current.then(()=>{if(g!==generation.current)throw Error("Inactive account");return invoke<Plan[]>("change_plan",{kind,id:id??null,title:title??null,dueMs:dueMs??null,reminder:reminder??null})});
    queue.current=task.then(()=>{},()=>{});
    return task.then(p=>{if(g===generation.current)setPlans(p);return true}).catch(e=>{if(g===generation.current)failure(e);return false}).finally(()=>{if(g===generation.current)setBusy(false)});
  }
  function reload(){
    const g=generation.current;setBusy(true);setError("");
    const task=queue.current.then(()=>{if(g!==generation.current)throw Error("Inactive account");return invoke<Plan[]>("load_plans")});
    queue.current=task.then(()=>{},()=>{});
    return task.then(p=>{if(g===generation.current)setPlans(p)}).catch(e=>{if(g===generation.current)failure(e)}).finally(()=>{if(g===generation.current)setBusy(false)});
  }
  function start(){if(remaining<=0)return;const t=Date.now();setNow(t);setFinished(false);setDeadline(t+remaining*1000)}
  function pause(){if(deadline!==null)setRemaining(Math.max(0,Math.ceil((deadline-Date.now())/1000)));setDeadline(null)}
  function reset(m=minutes){setMinutes(m);setDeadline(null);setRemaining(m*60);setFinished(false)}
  const due=plans.filter(p=>p.reminder&&!p.notified&&!p.done&&p.due_ms<=now);
  return {plans,error,busy,change,reload,now,due,minutes,remaining,running:deadline!==null,finished,start,pause,reset,clearFinished:()=>setFinished(false)};
}
export type PlannerModel=ReturnType<typeof usePlanner>;
export function StudyAlerts({model}:{model:PlannerModel}){
  const p=model.due[0];
  if(!p&&!model.finished)return null;
  return <div className="study-alert" role="status">{model.finished?<><Clock size={20}/><div><strong>Odak süresi tamamlandı.</strong><small>Bir mola verebilirsin.</small></div><button className="compact-button" onClick={model.clearFinished}>Kapat</button></>:p&&<><Bell size={20}/><div><strong>{p.title}</strong><small>{fmt(p.due_ms)} · Hatırlatıcı</small></div><button className="compact-button" disabled={model.busy} onClick={()=>void model.change("dismiss",p.id)}>Gördüm</button></>}</div>
}
export function FocusTimer({model:m,compact=false}:{model:PlannerModel;compact?:boolean}){
  const time=String(Math.floor(m.remaining/60)).padStart(2,"0")+":"+String(m.remaining%60).padStart(2,"0");
  return <div className={compact?"focus-timer compact":"focus-timer"}>{!compact&&<><h2><Clock size={19}/> Odak zamanlayıcısı</h2><p>Çalışma süreni belirle. Uygulama açıkken diğer ekranlarda da devam eder.</p><div className="timer-presets">{[15,25,50].map(n=><button key={n} className="compact-button" aria-pressed={m.minutes===n} disabled={m.running} onClick={()=>m.reset(n)}>{n} dk</button>)}</div></>}<strong className="timer-digits" aria-label="Kalan süre">{time}</strong><div className="timer-controls"><button className="compact-button" title={m.running?"Duraklat":"Başlat"} aria-label={m.running?"Duraklat":"Başlat"} disabled={!m.running&&m.remaining===0} onClick={m.running?m.pause:m.start}>{m.running?<Pause size={16}/>:<Play size={16}/>}</button><button className="compact-button" title="Sıfırla" aria-label="Zamanlayıcıyı sıfırla" onClick={()=>m.reset()}><RotateCcw size={16}/></button></div></div>
}
export function Dashboard({name,bookCount,member,model,openLibrary,openPlanner}:{name:string;bookCount:number;member:boolean;model:PlannerModel;openLibrary:()=>void;openPlanner:()=>void}){
  const upcoming=model.plans.filter(p=>!p.done).slice(0,4);
  return <><div className="page-head"><div><div className="eyebrow">ÇALIŞMA MERKEZİ</div><h1>Merhaba, {name}.</h1><p>Bugünkü akademik çalışma alanın.</p></div></div><div className="dashboard-grid"><section className="settings-section"><h2><BookOpen size={19}/> Kütüphane</h2><strong className="metric">{bookCount}</strong><p>{member?"Üyeliğin aktif.":"Öğrenci hesabın doğrulandı."}</p><button className="compact-button" onClick={openLibrary}>Kütüphaneyi aç</button></section><section className="settings-section"><h2><CalendarDays size={19}/> Yaklaşan planlar</h2>{upcoming.length?upcoming.map(p=><div className="plan-summary" key={p.id}><strong>{p.title}</strong><small>{fmt(p.due_ms)}</small></div>):<p>Henüz açık plan yok.</p>}<button className="compact-button" onClick={openPlanner}>Takvimi aç</button></section><section className="settings-section"><FocusTimer model={model}/></section></div></>
}
export function TimerPage({model:m}:{model:PlannerModel}){
  const [custom,setCustom]=useState("25");
  const total=m.minutes*60,progress=total>0?Math.max(0,Math.min(1,1-m.remaining/total)):0;
  return <><div className="page-head"><div><div className="eyebrow">SCHOLAR FOCUS</div><h1>Sayaç</h1><p>Kesintisiz çalışma seanslarını yönet.</p></div></div><section className="settings-section timer-page"><div className="timer-ring" style={{background:`conic-gradient(var(--accent) ${progress*360}deg,var(--line) 0deg)`}}><div className="timer-ring-inner"><span className="small muted">{m.running?"ÇALIŞIYOR":m.finished?"TAMAMLANDI":"HAZIR"}</span><FocusTimer model={m} compact/></div></div><div className="timer-config"><h2>Çalışma süresi</h2><div className="timer-presets">{[5,15,25,50,90].map(n=><button key={n} className="compact-button" disabled={m.running} aria-pressed={m.minutes===n} onClick={()=>{m.reset(n);setCustom(String(n))}}>{n} dk</button>)}</div><form className="timer-custom" onSubmit={e=>{e.preventDefault();const n=Number(custom);if(Number.isInteger(n)&&n>=1&&n<=180&&!m.running)m.reset(n)}}><label>Özel süre <input aria-label="Özel dakika" type="number" min={1} max={180} step={1} disabled={m.running} value={custom} onChange={e=>setCustom(e.target.value)}/></label><button className="compact-button" disabled={m.running}>Uygula</button></form><p className="small">Sayaç sayfalar arasında devam eder. Uygulamayı kapatınca veya oturumdan çıkınca sıfırlanır.</p></div></section></>
}
export default function Planner({model:m}:{model:PlannerModel}){
  const [month,setMonth]=useState(()=>new Date(new Date().getFullYear(),new Date().getMonth(),1));
  const [day,setDay]=useState(()=>localDay(new Date())),[title,setTitle]=useState(""),[time,setTime]=useState("18:00"),[reminder,setReminder]=useState(true),[error,setError]=useState("");
  const offset=(month.getDay()+6)%7,days=new Date(month.getFullYear(),month.getMonth()+1,0).getDate();
  const dateFor=(n:number)=>localDay(new Date(month.getFullYear(),month.getMonth(),n));
  const selected=m.plans.filter(p=>localDay(new Date(p.due_ms))===day);
  function move(n:number){setMonth(d=>new Date(d.getFullYear(),d.getMonth()+n,1))}
  async function add(e:React.FormEvent){e.preventDefault();setError("");const due=new Date(day+"T"+time).getTime();if(!title.trim()||!Number.isFinite(due)){setError("Başlık, tarih ve saat gerekli.");return}if(await m.change("add",undefined,title.trim(),due,reminder))setTitle("")}
  return <><div className="page-head"><div><div className="eyebrow">SCHOLAR PLANNER</div><h1>Takvim ve çalışma</h1><p>Derslerini, sınavlarını ve çalışma zamanlarını planla.</p></div></div>
  <div className="planner-grid"><section className="settings-section calendar"><div className="calendar-head"><button className="icon-button" aria-label="Önceki ay" onClick={()=>move(-1)}><ChevronLeft/></button><h2>{month.toLocaleDateString("tr-TR",{month:"long",year:"numeric"})}</h2><button className="icon-button" aria-label="Sonraki ay" onClick={()=>move(1)}><ChevronRight/></button></div><div className="calendar-grid">{["Pzt","Sal","Çar","Per","Cum","Cmt","Paz"].map(x=><small key={x}>{x}</small>)}{Array.from({length:offset},(_,i)=><span key={"blank"+i}/>)}{Array.from({length:days},(_,i)=>{const d=dateFor(i+1),count=m.plans.filter(p=>!p.done&&localDay(new Date(p.due_ms))===d).length;return <button key={d} className={"calendar-day"+(d===day?" selected":"")+(d===localDay(new Date())?" today":"")} aria-pressed={day===d} onClick={()=>setDay(d)}>{i+1}{count>0&&<small>{count}</small>}</button>})}</div><button className="compact-button" onClick={()=>{const t=new Date();setMonth(new Date(t.getFullYear(),t.getMonth(),1));setDay(localDay(t))}}>Bugün</button></section>
  <section className="settings-section"><h2>{new Date(day+"T12:00").toLocaleDateString("tr-TR",{dateStyle:"long"})}</h2><form className="planner-form" onSubmit={add}><label>Etkinlik<input required maxLength={200} value={title} onChange={e=>setTitle(e.target.value)} placeholder="Sınav, ders veya çalışma"/></label><label>Saat<input type="time" required value={time} onChange={e=>setTime(e.target.value)}/></label><label className="check-label"><input type="checkbox" checked={reminder} onChange={e=>setReminder(e.target.checked)}/> Uygulama içi hatırlatıcı</label><button type="submit" className="primary" disabled={m.busy}>Etkinlik ekle</button></form>{(error||m.error)&&<div className="error" role="alert">{error||m.error}</div>}{selected.map(p=><div className="plan-row" key={p.id}><div><strong style={{textDecoration:p.done?"line-through":"none"}}>{p.title}</strong><small>{fmt(p.due_ms)}{p.reminder?" · Hatırlatıcı":""}</small></div><button className="icon-button" disabled={m.busy} aria-label={p.done?"Yeniden aç":"Tamamla"} title={p.done?"Yeniden aç":"Tamamla"} onClick={()=>void m.change(p.done?"reopen":"complete",p.id)}><Check size={17}/></button><button className="icon-button" disabled={m.busy} aria-label="Etkinliği sil" title="Etkinliği sil" onClick={()=>void m.change("delete",p.id)}><Trash2 size={17}/></button></div>)}{!selected.length&&<p>Bu gün için plan yok.</p>}</section>
  </div><p className="small planner-footnote">Hatırlatıcılar uygulama açık ve oturum aktifken gösterilir. Takvim bu cihazda saklanır.</p></>
}

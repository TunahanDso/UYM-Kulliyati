import {useRef,useState,useEffect} from "react";
import {invoke} from "@tauri-apps/api/core";
import {ShieldCheck,Search,LockKeyhole,RefreshCw} from "lucide-react";
type Status={configured:boolean;eligible:boolean;ready:boolean};
type Entitlement={id:string;issuer:string;starts_at:string;ends_at:string;revoked_at:string|null};
type Student={user_id:string;active:boolean;entitlements:Entitlement[]};
type Pending={kind:"grant"|"revoke";target:string;address:string;days:number;reason:string;request:string};
const fmt=(s:string)=>new Date(s).toLocaleString("tr-TR");
export default function Admin({email,onExpired}:{email:string;onExpired:()=>void}){
 const [status,setStatus]=useState<Status|null>(null),[address,setAddress]=useState(""),[found,setFound]=useState<Student|null>(null),[searched,setSearched]=useState(""),[days,setDays]=useState("30"),[reason,setReason]=useState(""),[pending,setPending]=useState<Pending|null>(null),[approved,setApproved]=useState(false),[attempted,setAttempted]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState(""),[notice,setNotice]=useState("");
 const running=useRef(false),alive=useRef(true);
 useEffect(()=>{alive.current=true;return()=>{alive.current=false}},[]);
 const fail=(e:unknown)=>{if(!alive.current)return;const msg=typeof e==="string"?e:"Yönetim işlemi tamamlanamadı.";setError(msg);if(msg.startsWith("Oturum sona erdi"))onExpired()};
 async function run(fn:()=>Promise<void>){if(running.current)return;running.current=true;setBusy(true);setError("");setNotice("");try{await fn()}catch(e){fail(e)}finally{running.current=false;if(alive.current)setBusy(false)}}
 function check(){void run(async()=>{setStatus(null);setFound(null);setSearched("");setPending(null);setApproved(false);setAttempted(false);const s=await invoke<Status>("admin_status",{email});if(alive.current)setStatus(s)})}
 function lookup(){if(pending)return;void run(async()=>{setFound(null);setSearched("");const a=address.trim().toLowerCase();const student=await invoke<Student|null>("admin_lookup",{email,targetEmail:a});if(alive.current){setFound(student);setSearched(a);setReason("");setDays("30");if(!student)setNotice("Doğrulanmış öğrenci bulunamadı.")}})}
 function prepare(kind:"grant"|"revoke",target:string){
  if(!found||!status?.ready||busy||pending||searched===email)return;
  const r=reason.trim(),n=Number(days);
  if(r.length<3||r.length>300||kind==="grant"&&(!Number.isInteger(n)||n<1||n>366)){setError("Geçerli gerekçe (3–300 karakter) ve 1–366 gün gir.");return}
  setPending({kind,target,address:searched,days:n,reason:r,request:crypto.randomUUID()});setApproved(false);setAttempted(false);setError("");setNotice("");
 }
 function commit(){const p=pending;if(!p||!approved||busy)return;setAttempted(true);void run(async()=>{
  if(p.kind==="grant")await invoke<string>("admin_grant",{email,target:p.target,days:p.days,reason:p.reason,request:p.request});
  else await invoke<string>("admin_revoke",{email,entitlement:p.target,reason:p.reason,request:p.request});
  if(!alive.current)return;
  setPending(null);setApproved(false);setAttempted(false);setFound(null);setNotice("İşlem sunucu tarafından onaylandı.");
  const s=await invoke<Student|null>("admin_lookup",{email,targetEmail:p.address});if(alive.current)setFound(s);
 })}
 return <><div className="page-head"><div><div className="eyebrow">SCHOLAR ADMIN</div><h1>Üyelik yönetimi</h1><p>Yalnızca yetkili yönetici ve ikinci faktör doğrulaması ile.</p></div></div>
 <section className="settings-section cloud-section"><h2><ShieldCheck size={20}/> Yetki denetimi</h2><p>{!status?"Yönetim yetkini sunucudan denetle.":!status.configured?"Yönetim sunucusu henüz yapılandırılmadı.":!status.eligible?"Bu hesap yönetici olarak atanmadı.":!status.ready?"Yönetici hesabı doğrulandı; AAL2 gerekli. İkinci faktör ekranı sonraki entegrasyon aşamasında.":"Yönetici ve AAL2 doğrulaması başarılı."}</p><button className="compact-button" disabled={busy||!!pending} onClick={check}><RefreshCw size={16}/> Yetkiyi denetle</button></section>
 {error&&<div role="alert" className="error">{error}</div>}{notice&&<div role="status" className="notice">{notice}</div>}
 {status?.ready?<section className="settings-section cloud-section"><h2><Search size={19}/> Öğrenci sorgula</h2><form className="profile-form" onSubmit={e=>{e.preventDefault();lookup()}}><label>Tam öğrenci e-postası<input type="email" required maxLength={254} value={address} disabled={busy||!!pending} onChange={e=>{setAddress(e.target.value);setFound(null);setSearched("")}}/></label><button className="primary" disabled={busy||!!pending}>Sorgula</button></form>
 {found&&<><h3>{searched} · {found.active?"Aktif erişim":"Aktif erişim yok"}</h3><div className="advanced-fields"><label className="advanced-field">Süre (gün)<input type="number" min="1" max="366" value={days} onChange={e=>setDays(e.target.value)} disabled={busy||!!pending}/></label><label className="advanced-field">İşlem gerekçesi<input value={reason} maxLength={300} onChange={e=>setReason(e.target.value)} disabled={busy||!!pending}/></label></div><button className="primary" disabled={busy||!!pending||searched===email} onClick={()=>prepare("grant",found.user_id)}>Ücretsiz erişim tanımla</button>
 {found.entitlements.map(e=><div className="plan-summary" key={e.id}><strong>{e.issuer==="payment"?"Ödeme":e.issuer==="trial"?"Deneme":"Yönetici"} · {e.revoked_at?"İptal edildi":Date.parse(e.ends_at)<=Date.now()?"Süresi doldu":"Geçerli kayıt"}</strong><small>{fmt(e.starts_at)} – {fmt(e.ends_at)}</small>{e.revoked_at&&<small>İptal: {fmt(e.revoked_at)}</small>}{!e.revoked_at&&e.issuer!=="payment"&&<button className="compact-button" disabled={busy||!!pending||searched===email} onClick={()=>prepare("revoke",e.id)}>Erişimi iptal et</button>}</div>)}</>}
 {pending&&<div className="cloud-confirm"><h3>İşlem onayı</h3><p>{pending.address} · {pending.kind==="grant"?pending.days+" günlük erişim":"Seçilen erişimin iptali"} · {pending.reason}</p>{attempted&&<p className="small">Sonuç belirsizse aynı işlem kimliğiyle yeniden dene; ikinci bir erişim oluşturulmaz.</p>}<label className="setting-toggle">İşlemi onaylıyorum<input type="checkbox" checked={approved} onChange={e=>setApproved(e.target.checked)} disabled={busy}/></label><div className="cloud-actions"><button className="primary" disabled={!approved||busy} onClick={commit}>{attempted?"Aynı işlemi yeniden dene":"Onayla"}</button><button className="compact-button" disabled={busy} onClick={()=>{if(attempted&&!window.confirm("İşlem sonucu belirsiz olabilir. Yeni işlem oluşturmadan önce öğrenci kaydını yeniden denetlemelisin. Vazgeçilsin mi?"))return;setPending(null);setFound(null);setSearched("");setAttempted(false);setApproved(false)}}>Vazgeç</button></div></div>}</section>:<section className="settings-section"><h2><LockKeyhole size={19}/> Yönetim kilitli</h2><p>Sunucu yetkisi ve AAL2 doğrulaması olmadan öğrenci verisi veya üyelik işlemleri erişilebilir değildir.</p></section>}</>
}

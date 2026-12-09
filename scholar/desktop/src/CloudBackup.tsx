import {useState,useRef,useEffect} from "react";
import {invoke} from "@tauri-apps/api/core";
import {Cloud,CloudUpload,CloudDownload,ShieldCheck,RefreshCw,Trash2} from "lucide-react";
type Summary={reading:number;bookmarks:number;notes:number;markup:number;planner:number;notebook:number;bytes:number};
type Preview={summary:Summary;digest:string};
type Remote={revision:number;updated_at:string;backup:Preview|null};
type Overview={local:Preview;remote:Remote|null};
const labels=[["reading","Okuma konumları"],["bookmarks","Yer imleri"],["notes","Sayfa notları"],["markup","Çizimli sayfalar"],["planner","Planlar"],["notebook","Defter kayıtları"]] as const;
const count=(s:Summary)=>labels.reduce((n,[k])=>n+s[k],0);
function SummaryCard({title,summary}:{title:string;summary:Summary}){return <div className="cloud-summary"><h3>{title}</h3><div className="cloud-metrics">{labels.map(([k,label])=><div key={k}><strong>{summary[k]}</strong><small>{label}</small></div>)}</div><p className="small">{(summary.bytes/1024).toFixed(1)} KiB · Yedek biçimi 1</p></div>}
export default function CloudBackup({email,onExpired,onRestored}:{email:string;onExpired:()=>void;onRestored:()=>void}){
 const [data,setData]=useState<Overview|null>(null),[busy,setBusy]=useState(false),[error,setError]=useState(""),[notice,setNotice]=useState(""),[confirm,setConfirm]=useState<"upload"|"restore"|"clear"|null>(null),[consent,setConsent]=useState(false);
 const alive=useRef(true),running=useRef(false);
 useEffect(()=>{alive.current=true;return()=>{alive.current=false}},[]);
 function failure(e:unknown){if(!alive.current)return;const msg=typeof e==="string"?e:"Bulut işlemi tamamlanamadı.";setError(msg);if(msg.startsWith("Oturum sona erdi"))onExpired()}
 async function refresh(){if(running.current)return;running.current=true;setBusy(true);setError("");setNotice("");setData(null);setConfirm(null);setConsent(false);
  try{const next=await invoke<Overview>("cloud_overview",{email});if(alive.current)setData(next)}catch(e){failure(e)}finally{running.current=false;if(alive.current)setBusy(false)}
 }
 async function perform(){if(running.current||!data||!confirm||!consent)return;const action=confirm;running.current=true;setBusy(true);setError("");setNotice("");setConfirm(null);setConsent(false);
  try{
   if(action==="upload"){await invoke<number>("cloud_upload",{email,expected:data.remote?.revision??0,digest:data.local.digest});}
   else if(action==="restore"){if(!data.remote?.backup)throw Error("Yedek yok");await invoke<Summary>("cloud_restore",{email,expected:data.remote.revision,digest:data.remote.backup.digest});onRestored();}
   else{if(!data.remote?.backup)throw Error("Yedek yok");await invoke<number>("cloud_clear",{email,expected:data.remote.revision});}
   if(alive.current){setNotice(action==="upload"?"Bulut yedeği oluşturuldu.":action==="restore"?"Yedek bu cihaza geri yüklendi.":"Bulut yedeği silindi. Yerel veriler korunuyor.");setData(null);try{setData(await invoke<Overview>("cloud_overview",{email}))}catch(e){failure(e)}}
  }catch(e){if(alive.current)setData(null);failure(e)}finally{running.current=false;if(alive.current)setBusy(false)}
 }
 function choose(a:"upload"|"restore"|"clear"){setConfirm(a);setConsent(false);setNotice("");setError("")}
 const remote=data?.remote,local=data?.local;
 return <><div className="page-head"><div><div className="eyebrow">SCHOLAR CLOUD</div><h1>Çalışma yedeği</h1><p>Notlarını ve kişisel çalışma verilerini güvenli bir şekilde taşı.</p></div></div>
 <section className="settings-section cloud-section"><h2><ShieldCheck size={20}/> Gizlilik ve kontrol</h2><p>Bu özellik otomatik senkronizasyon yapmaz. Yalnızca açıkça onayladığında yedek oluşturur. PDF dosyaları, şifreler ve oturum anahtarları yedeklenmez. Bulut yedeği uçtan uca şifreli değildir.</p><p className="small">Bu hesabın kayıtlarıyla sınırlı · 1,5 MB yerel yedek sınırı · Mevcut verilerin üzerine geri yükleme kapalı.</p><button className="compact-button" disabled={busy} onClick={()=>void refresh()}><RefreshCw size={16}/>{busy?"İşleniyor…":"Yerel ve bulut durumunu denetle"}</button></section>
 {notice&&<div className="notice" role="status">{notice}</div>}{error&&<div className="error" role="alert">{error}</div>}
 {data&&local&&<section className="settings-section cloud-section"><h2><Cloud size={20}/> Yedek durumu</h2><div className="cloud-grid"><SummaryCard title="Bu cihaz" summary={local.summary}/>{remote?.backup?<SummaryCard title="Bulut yedeği" summary={remote.backup.summary}/>:<div className="cloud-summary"><h3>Bulut yedeği</h3><p>Aktif yedek yok.</p></div>}</div>{remote&&<p className="small">Revizyon {remote.revision} · {new Date(remote.updated_at).toLocaleString("tr-TR")}</p>}
 <div className="cloud-actions"><button className="primary" disabled={busy||count(local.summary)===0} onClick={()=>choose("upload")}><CloudUpload size={17}/>{remote?.backup?"Bulut yedeğini yenile":"Yedek oluştur"}</button><button className="compact-button" disabled={busy||!remote?.backup||count(local.summary)!==0} onClick={()=>choose("restore")}><CloudDownload size={17}/>Bu cihaza geri yükle</button><button className="compact-button" disabled={busy||!remote?.backup} onClick={()=>choose("clear")}><Trash2 size={17}/>Bulut yedeğini sil</button></div>
 {count(local.summary)>0&&<p className="small">Geri yükleme yalnızca yerel çalışma alanı boşken mümkündür. Mevcut verilerini silmez veya değiştirmez.</p>}
 {confirm&&<div className="cloud-confirm"><h3>{confirm==="upload"?"Yedek oluşturma onayı":confirm==="restore"?"Geri yükleme onayı":"Bulut yedeğini silme onayı"}</h3><p>{confirm==="upload"?"Gösterilen yerel kayıtlar sunucuya gönderilecek. Varsa önceki bulut yedeği bu kayıtlarla değiştirilecek.":confirm==="restore"?"Gösterilen bulut yedeği bu hesabın boş yerel çalışma alanına aktarılacak.": "Bulut yedeğinin içeriği silinecek; bu cihazdaki kayıtlar korunacak."}</p><label className="setting-toggle"><span>İşlemi anladım ve onaylıyorum.</span><input type="checkbox" checked={consent} onChange={e=>setConsent(e.target.checked)}/></label><div className="cloud-actions"><button className="primary" disabled={!consent||busy} onClick={()=>void perform()}>Onayla</button><button className="compact-button" onClick={()=>{setConfirm(null);setConsent(false)}}>Vazgeç</button></div></div>}</section>}
 </>}

import {useEffect,useState} from "react";
import {Channel,invoke} from "@tauri-apps/api/core";
import {Download,RefreshCw,ShieldCheck} from "lucide-react";
type Status={enabled:boolean;current:string;available:string|null;notes:string|null};
export default function Updates(){
 const [status,setStatus]=useState<Status|null>(null),[busy,setBusy]=useState(false),[installing,setInstalling]=useState(false),[bytes,setBytes]=useState(0),[error,setError]=useState("");
 async function check(){setBusy(true);setError("");setStatus(null);try{setStatus(await invoke<Status>("check_update"))}catch(e){setError(typeof e==="string"?e:"Güncelleme kontrolü başarısız.")}finally{setBusy(false)}}
 useEffect(()=>{void check()},[]);
 async function install(){if(!status?.available||busy||installing)return;if(!window.confirm("Güncelleme yüklenirken uygulama kapanabilir. Kaydedilmemiş tüm çalışmalarını kaydettiğinden emin misin?"))return;
 setInstalling(true);setError("");setBytes(0);const progress=new Channel<number>();progress.onmessage=setBytes;
 try{await invoke("install_update",{expected:status.available,progress})}catch(e){setStatus(null);setError(typeof e==="string"?e:"Kurulum başlatılamadı.")}finally{setInstalling(false)}
 }
 return <section className="settings-section"><h2><Download size={19}/> Uygulama güncellemeleri</h2><p>Mevcut sürüm: {status?.current??"0.2.3"}</p>
 {status&&!status.enabled&&<p className="small">İç test EXE'si. İmzalı kurulum paketiyle güncelleme kanalı etkinleşir.</p>}
 {status?.enabled&&<><p className="small"><ShieldCheck size={14}/> İmzalı yayın kanalı · HTTPS</p>{status.available?<><p>Yeni sürüm: <strong>{status.available}</strong></p>{status.notes&&<p style={{whiteSpace:"pre-wrap"}}>{status.notes}</p>}<button className="primary" disabled={busy||installing} onClick={()=>void install()}>{installing?"İndiriliyor ve doğrulanıyor…":"İndir ve kur"}</button></>:<p>Yeni sürüm bulunamadı.</p>}</>}
 {installing&&<p role="status">{(bytes/1024/1024).toFixed(1)} MB indirildi. İmza doğrulanmadan kurulum yapılmaz.</p>}
 {error&&<div className="error" role="alert">{error}<p className="small">Yeni bir kontrol yaparak sürüm bilgisini tekrar doğrulayabilirsin. Başarısız doğrulamada kurulum başlatılmaz.</p></div>}<button className="compact-button" disabled={busy||installing} onClick={()=>void check()}><RefreshCw size={16}/> {busy?"Kontrol ediliyor…":"Güncellemeleri denetle"}</button></section>
}

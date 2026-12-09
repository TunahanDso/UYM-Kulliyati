import React, {useEffect,useState,useRef,useCallback} from "react";
import {createRoot} from "react-dom/client";
import {invoke} from "@tauri-apps/api/core";
import {BookOpen,Library as LibraryIcon,Search,Sun,Moon,LogOut,RefreshCw,ShieldCheck,ArrowRight,PanelLeftClose,PanelLeftOpen,GraduationCap,Settings,Pencil,CalendarDays,LayoutDashboard,NotebookPen,Timer,Calculator,Bell,FlaskConical,Headphones,Users,FileText,MessagesSquare,Sparkles} from "lucide-react";
import "./styles.css";
import Reader from "./Reader";
import {ExperiencePage,StudyDock,SessionDraftContext,type DraftStore,type StudyTab,type ExperienceView} from "./ScholarExperience";
import {NewsBell,NewsCenter,useNewsRead,type NewsItem} from "./NewsCenter";
import Notebook from "./Notebook";
import EngineeringCalculator from "./EngineeringCalculator";
import type {LivePlan} from "./academicTaxonomy";
import Catalog,{CatalogDetails,mergeCatalog,type CatalogBook,type EditorialBook} from "./CatalogView";
import {useAppearance,AppearanceSettings} from "./Appearance";
import Planner,{usePlanner,StudyAlerts,Dashboard,TimerPage} from "./Planner";
type Book={book_id:string;title:string};
type Profile={username:string;display_name:string};
type Library={email:string;books:Book[];member:boolean;profile:Profile|null;editorial:EditorialBook[];editorial_online:boolean;news:NewsItem[];news_online:boolean;planned:LivePlan[];planned_online:boolean};
type AuthMode="login"|"signup"|"confirm"|"recover"|"reset";
type View="dashboard"|"library"|"account"|"settings"|"planner"|"notebook"|"timer"|"calculator"|"news"|ExperienceView;
function retainLiveCache(old:Library|null,next:Library):Library{if(old?.email!==next.email)return next;return {...next,news:next.news_online?next.news:old.news,editorial:next.editorial_online?next.editorial:old.editorial,planned:next.planned_online?next.planned:old.planned};}
const message=(error:unknown)=>typeof error==="string"?error:"İşlem tamamlanamadı. Bağlantınızı kontrol edin.";
function App(){
  const [appearance,setAppearance]=useAppearance();
  const theme=appearance.theme;
  const [editingProfile,setEditingProfile]=useState(false);
  const [data,setData]=useState<Library|null>(null),[busy,setBusy]=useState(false),[error,setError]=useState("");
  const [email,setEmail]=useState(""),[password,setPassword]=useState(""),[query,setQuery]=useState("");
  const [mode,setMode]=useState<AuthMode>("login"),[code,setCode]=useState(""),[notice,setNotice]=useState("");
  const [username,setUsername]=useState(""),[displayName,setDisplayName]=useState("");
  const [view,setView]=useState<View>("dashboard"),[collapsed,setCollapsed]=useState(false),[selected,setSelected]=useState<CatalogBook|null>(null);
  const [studyTab,setStudyTab]=useState<StudyTab|null>(null);
  const [sessionDrafts,setSessionDrafts]=useState<DraftStore>({});
  const notebookDirty=useRef(false);
  const reportNotebookDirty=useCallback((dirty:boolean)=>{notebookDirty.current=dirty},[]);
  function navigate(next:View){if(notebookDirty.current&&next!=="notebook"&&!window.confirm("Kaydedilmemiş not değişiklikleri silinsin mi?"))return;setView(next)}
  const [reading,setReading]=useState<Book|null>(null);
  const expire=useCallback(()=>{setData(null);setReading(null);setSelected(null);setStudyTab(null);setSessionDrafts({});setMode("login");setNotice("");setError("Oturum sona erdi. Yeniden giriş yapın.")},[]);
  const planner=usePlanner(!!data,expire,data?.email??"");
  const newsRead=useNewsRead(data?.email??"");
  function openNewsBook(id:string){if(!data)return;const book=mergeCatalog(data.books,data.editorial,data.planned).find(b=>b.book_id===id);if(book)setSelected(book);else{setView("library");setQuery(id)}}
  const newsProps={items:data?.news??[],read:newsRead.read,mark:newsRead.mark,online:data?.news_online??false,openBook:openNewsBook};
  const unreadNews=newsProps.items.filter(n=>!newsProps.read.has(n.event_key)).length;
  const searchRef=useRef<HTMLInputElement>(null);
  const dialogRef=useRef<HTMLDialogElement>(null);
  useEffect(()=>{const onKey=(e:KeyboardEvent)=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="k"&&data){e.preventDefault();navigate("library");requestAnimationFrame(()=>searchRef.current?.focus())}};window.addEventListener("keydown",onKey);return()=>window.removeEventListener("keydown",onKey)},[data]);
  useEffect(()=>{if(selected&&!dialogRef.current?.open)dialogRef.current?.showModal();else if(!selected&&dialogRef.current?.open)dialogRef.current.close()},[selected]);
  useEffect(()=>{setUsername(data?.profile?.username??"");setDisplayName(data?.profile?.display_name??"")},[data?.profile?.username,data?.profile?.display_name]);
  function changeMode(next:AuthMode){setMode(next);setError("");setNotice("");setPassword("");setCode("")}
  async function login(e:React.FormEvent){
    e.preventDefault();if(busy)return;setBusy(true);setError("");
    setNotice("");
    try{
      if(mode==="signup"){await invoke("signup",{email,password});setMode("confirm");setNotice("E-postanı kontrol et ve son gelen doğrulama kodunu gir.")}
      else if(mode==="recover"){await invoke("request_recovery",{email});setMode("reset");setNotice("Hesabın uygunsa e-postana kurtarma kodu gönderildi.")}
      else if(mode==="reset"){await invoke("complete_recovery",{email,code,password});setMode("login");setNotice("Şifren güncellendi. Yeni şifrenle giriş yap.")}
      else {
        const next=mode==="confirm"?await invoke<Library>("confirm_signup",{email,code}):await invoke<Library>("login",{email,password});
        setData(next);setEditingProfile(!next.profile);setView(next.profile?"dashboard":"account");setQuery("");setMode("login");
      }
    }catch(e){setError(message(e))}
    finally{setPassword("");setCode("");setBusy(false)}
  }
  async function saveProfile(e:React.FormEvent){
    e.preventDefault();if(busy)return;setBusy(true);setError("");setNotice("");
    try{const next=await invoke<Library>("save_profile",{username,displayName});setData(old=>old?.email===next.email?retainLiveCache(old,next):old);setEditingProfile(false);setNotice("Profil güncellendi.")}
    catch(e){if(message(e).startsWith("Oturum sona erdi"))expire();else setError(message(e))}finally{setBusy(false)}
  }
  async function refresh(){if(busy)return;setBusy(true);setError("");try{const next=await invoke<Library>("refresh_library");setData(old=>old?.email===next.email?retainLiveCache(old,next):old)}catch(e){if(message(e).startsWith("Oturum sona erdi"))expire();else setError(message(e))}finally{setBusy(false)}}
  async function logout(){if(busy)return;if(notebookDirty.current&&!window.confirm("Kaydedilmemiş not değişiklikleri silinsin mi?"))return;setBusy(true);try{await invoke("logout")}catch(e){setError(message(e))}finally{setData(null);setReading(null);setSelected(null);setStudyTab(null);setSessionDrafts({});setQuery("");setNotice("");setMode("login");setBusy(false)}}
  useEffect(()=>{
    if(!data||reading||busy)return;
    const account=data.email;let cancelled=false,running=false;
    async function poll(){if(cancelled||running)return;running=true;try{const next=await invoke<Library>("refresh_library");if(!cancelled&&next.email===account)setData(old=>old?.email===account?retainLiveCache(old,next):old)}catch(e){if(!cancelled&&message(e).startsWith("Oturum sona erdi"))expire()}finally{running=false}}
    void poll();const t=window.setInterval(()=>void poll(),60_000);
    return()=>{cancelled=true;window.clearInterval(t)};
  },[data?.email,reading,busy,expire]);
  const themeButton=<button className="icon-button" aria-label={theme==="dark"?"Açık tema":"Koyu tema"} title={theme==="dark"?"Açık tema":"Koyu tema"} onClick={()=>setAppearance({...appearance,theme:theme==="dark"||theme==="slate"?"light":"dark"})}>{theme==="dark"?<Sun size={19}/>:<Moon size={19}/>}</button>;
  if(!data)return <div className="auth-layout">
    <aside className="auth-brand"><div className="brand"><span className="brand-mark"><BookOpen/></span><div>UYM <strong>Scholar</strong><small>TUNIX · DIGITAL LIBRARY</small></div></div><div className="brand-copy"><div className="eyebrow">MÜHENDİSLİK KÜTÜPHANESİ</div><h1>Bilginin<br/>yeni çalışma<br/>alanı.</h1><p>UYM Külliyatı için tasarlanmış dijital akademik çalışma ortamı.</p><div className="brand-rule"/></div><div className="brand-footer"><GraduationCap size={20}/> YTÜ öğrencileri için bağımsız bir ürün.</div></aside>
    <main className="auth-main"><div className="auth-tools"><span className="environment">STAGING · 0.3.3</span>{themeButton}</div><form className="login" onSubmit={login}>
      <div className="eyebrow">ÖĞRENCİ HESABI</div>
      <h2>{{login:"Kütüphanene hoş geldin.",signup:"Hesabını oluştur.",confirm:"E-postanı doğrula.",recover:"Şifreni kurtar.",reset:"Yeni şifre belirle."}[mode]}</h2>
      <p>{{login:"Doğrulanmış üniversite hesabınla devam et.",signup:"Yalnızca YTÜ öğrenci e-postası ile kayıt olabilirsin.",confirm:"Son gelen altı haneli kodu kullan.",recover:"Üniversite e-postana kurtarma kodu gönder.",reset:"Gelen kodu ve yeni şifreni gir."}[mode]}</p>
      <label htmlFor="email">Üniversite e-postası</label><input id="email" type="email" autoComplete="username" placeholder="ad.soyad@std.yildiz.edu.tr" value={email} onChange={e=>setEmail(e.target.value)} required disabled={busy||mode==="confirm"||mode==="reset"}/>
      {(mode==="confirm"||mode==="reset")&&<><label htmlFor="otp">Doğrulama kodu</label><input id="otp" inputMode="numeric" autoComplete="one-time-code" maxLength={6} pattern="[0-9]{6}" value={code} onChange={e=>setCode(e.target.value.replace(/\D/g,"").slice(0,6))} required disabled={busy}/></>}
      {(mode==="login"||mode==="signup"||mode==="reset")&&<><label htmlFor="password">{mode==="reset"?"Yeni şifre":"Şifre"}</label><input id="password" type="password" autoComplete={mode==="login"?"current-password":"new-password"} minLength={mode==="login"?undefined:12} maxLength={128} value={password} onChange={e=>setPassword(e.target.value)} required disabled={busy}/>{mode!=="login"&&<p className="small">En az 12 karakter; büyük ve küçük harf, rakam.</p>}</>}
      {error&&<div className="error" role="alert">{error}</div>}{notice&&<div className="notice" role="status">{notice}</div>}
      <button className="primary" disabled={busy} type="submit">{busy?"Bağlanıyor…":{login:"Giriş yap",signup:"Kayıt ol",confirm:"Doğrula",recover:"Kod gönder",reset:"Şifreyi güncelle"}[mode]}<ArrowRight size={18}/></button>
      <div className="auth-links">{mode==="login"?<><button type="button" disabled={busy} onClick={()=>changeMode("signup")}>Hesap oluştur</button><button type="button" disabled={busy} onClick={()=>changeMode("recover")}>Şifremi unuttum</button></>:<button type="button" disabled={busy} onClick={()=>changeMode("login")}>Giriş ekranına dön</button>}</div>
      <p className="note"><ShieldCheck size={17}/> Oturum verisi yalnızca uygulama belleğinde tutulur.</p>
      </form><footer>© Tunix · UYM Scholar · Üniversitenin resmî ürünü değildir.</footer></main>
  </div>;
  if(reading)return <><Reader key={reading.book_id} book={reading} close={()=>{setReading(null);void refresh()}} onExpired={expire} timer={planner}/><StudyAlerts model={planner}/></>;

  return <SessionDraftContext.Provider value={{drafts:sessionDrafts,save:(key,value)=>setSessionDrafts(old=>({...old,[key]:value}))}}><div className={collapsed?"shell collapsed":"shell"}>
    <aside className="sidebar"><div className="brand"><span className="brand-mark"><BookOpen/></span>{!collapsed&&<div>UYM <strong>Scholar</strong><small>ACADEMIC LIBRARY</small></div>}</div><nav aria-label="Ana menü">{([{title:"Öğrenme",items:[{id:"dashboard",name:"Çalışma merkezi",Icon:LayoutDashboard},{id:"library",name:"Kütüphane",Icon:LibraryIcon},{id:"labs",name:"Laboratuvarlar",Icon:FlaskConical},{id:"audio",name:"Sesli öğrenme",Icon:Headphones}]},{title:"Çalışma",items:[{id:"notebook",name:"Not defteri",Icon:NotebookPen},{id:"calculator",name:"Hesap makinesi",Icon:Calculator},{id:"planner",name:"Takvim",Icon:CalendarDays},{id:"timer",name:"Sayaç",Icon:Timer}]},{title:"Topluluk",items:[{id:"community",name:"Topluluk",Icon:Users},{id:"publications",name:"Yayınlar",Icon:FileText},{id:"messages",name:"Mesajlar",Icon:MessagesSquare}]},{title:"Hesap",items:[{id:"news",name:"Bildirimler",Icon:Bell},{id:"account",name:"Hesap",Icon:GraduationCap},{id:"settings",name:"Ayarlar",Icon:Settings}]}] as const).map(group=><div className="nav-group" key={group.title}>{!collapsed&&<div className="nav-group-title">{group.title}</div>}{group.items.map(({id,name,Icon})=><button key={id} title={name} aria-label={name} aria-current={view===id?"page":undefined} className={view===id?"nav active":"nav"} onClick={()=>{setNotice("");navigate(id)}}><Icon size={19}/>{!collapsed&&name}{id==="timer"&&planner.running&&<span className="timer-nav-dot" aria-label="Sayaç çalışıyor"/>}{id==="news"&&unreadNews>0&&<span className="news-nav-count">{unreadNews>99?"99+":unreadNews}</span>}</button>)}</div>)}</nav><div className="sidebar-bottom">{!collapsed&&<div className="small muted">İÇ TEST · 0.3.3</div>}<button title="Çıkış yap" className="nav" onClick={logout} disabled={busy}><LogOut size={19}/>{!collapsed&&"Çıkış yap"}</button></div></aside>
    <div className="workspace"><header className="toolbar"><button className="icon-button" aria-label="Kenar çubuğunu değiştir" onClick={()=>setCollapsed(v=>!v)}>{collapsed?<PanelLeftOpen size={20}/>:<PanelLeftClose size={20}/>}</button><span className="crumb">{{dashboard:"Çalışma merkezi",library:"Kütüphane",account:"Hesap",settings:"Ayarlar",planner:"Takvim",notebook:"Not defteri",timer:"Sayaç",calculator:"Hesap makinesi",news:"Bildirim merkezi",labs:"Laboratuvarlar",audio:"Sesli öğrenme",community:"Topluluk",publications:"Yayınlar",messages:"Mesajlar"}[view]}</span><div className="spacer"/>{view==="library"&&<div className="search"><Search size={17}/><input ref={searchRef} aria-label="Kitap ara" placeholder="Kitap ara…" value={query} onChange={e=>setQuery(e.target.value)}/><kbd>Ctrl K</kbd></div>}<button className="icon-button" aria-label="Yenile" title="Yenile" disabled={busy} onClick={refresh}><RefreshCw size={18}/></button><button className="icon-button" title="Çalışma asistanı" aria-label="Çalışma asistanı" aria-pressed={!!studyTab} onClick={()=>setStudyTab(t=>t?null:"assistant")}><Sparkles size={19}/></button><NewsBell {...newsProps} openCenter={()=>navigate("news")}/>{themeButton}</header>
    <div className={"workspace-body"+(studyTab?" with-dock":"")}><main className="content">{error&&<div role="alert" className="error">{error}</div>}{view==="library"?<Catalog published={data.books} editorial={data.editorial} planned={data.planned} planOnline={data.planned_online} online={data.editorial_online} member={data.member} query={query} select={setSelected}/>:view==="news"?<NewsCenter {...newsProps}/>:view==="dashboard"?<Dashboard name={data.profile?.display_name||"Öğrenci"} bookCount={data.books.length} member={data.member} model={planner} openLibrary={()=>navigate("library")} openPlanner={()=>navigate("planner")}/>:view==="notebook"?<Notebook onExpired={expire} onDirty={reportNotebookDirty}/>:view==="calculator"?<EngineeringCalculator/>:view==="timer"?<TimerPage model={planner}/>:view==="planner"?<Planner model={planner}/>:view==="settings"?<AppearanceSettings value={appearance} onChange={setAppearance}/>:view==="labs"||view==="audio"||view==="community"||view==="publications"||view==="messages"?<ExperiencePage key={view} view={view} books={view==="labs"?mergeCatalog(data.books,data.editorial,data.planned):data.books}/>:<><div className="page-head"><div><div className="eyebrow">ÖĞRENCİ HESABI</div><h1>Hesap</h1><p>Kimlik ve erişim durumunu görüntüle.</p></div></div><section className="account-card"><div className="avatar profile-avatar">{(data.profile?.display_name||data.email).slice(0,1).toLocaleUpperCase("tr")}</div><div><h3>{data.profile?.display_name||"Öğrenci"}</h3>{data.profile&&<p>@{data.profile.username}</p>}<p>{data.email}</p><span className="verified-label"><ShieldCheck size={14}/> Doğrulanmış öğrenci</span></div>{data.profile&&!editingProfile&&<button className="compact-button" onClick={()=>{setNotice("");setUsername(data.profile!.username);setDisplayName(data.profile!.display_name);setEditingProfile(true)}}><Pencil size={15}/> Düzenle</button>}</section><section className="account-card"><LibraryIcon/><div><h3>Kütüphane üyeliği</h3><p>{data.member?"Aktif":"Aktif üyelik yok"}</p></div></section>{(editingProfile||!data.profile)&&<form className="profile-form" onSubmit={saveProfile}><h2>Öğrenci profili</h2><p>Görünen adını ve benzersiz kullanıcı adını belirle.</p><label htmlFor="displayName">Görünen ad</label><input id="displayName" value={displayName} onChange={e=>setDisplayName(e.target.value)} maxLength={100} required disabled={busy}/><label htmlFor="username">Kullanıcı adı</label><input id="username" value={username} onChange={e=>setUsername(e.target.value)} pattern="[a-z0-9_]{3,32}" maxLength={32} required disabled={busy}/>{notice&&<div className="notice" role="status">{notice}</div>}<div className="form-actions"><button className="primary" type="submit" disabled={busy}>{busy?"Kaydediliyor…":"Profili kaydet"}</button>{data.profile&&<button className="compact-button" type="button" disabled={busy} onClick={()=>{setEditingProfile(false);setNotice("");setError("")}}>Vazgeç</button>}</div></form>}{data.profile&&!editingProfile&&notice&&<div className="notice" role="status">{notice}<button className="compact-button" onClick={()=>setNotice("")}>Kapat</button></div>}</>}</main>{studyTab&&<StudyDock tab={studyTab} change={setStudyTab} close={()=>setStudyTab(null)} books={data.books}/>}</div>
    <footer className="status"><span><i/> Staging bağlantısı</span><span>{busy?"İşlem sürüyor…":"UYM Scholar · 0.3.3"}</span></footer></div>
    <StudyAlerts model={planner}/><dialog ref={dialogRef} className="dialog" onCancel={()=>setSelected(null)} onClose={()=>setSelected(null)}>{selected&&<CatalogDetails book={mergeCatalog(data.books,data.editorial,data.planned).find(b=>b.book_id===selected.book_id)??{...selected,available:false}} member={data.member} open={()=>{if(data.member&&data.books.some(b=>b.book_id===selected.book_id)){setReading(selected);setSelected(null)}}} close={()=>setSelected(null)}/>}</dialog>
  </div></SessionDraftContext.Provider>
}
createRoot(document.getElementById("root")!).render(<App/>);

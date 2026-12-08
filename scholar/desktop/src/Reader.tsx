import {useEffect,useRef,useState} from "react";
import {invoke} from "@tauri-apps/api/core";
import {getDocument,GlobalWorkerOptions,type PDFDocumentProxy,type RenderTask} from "pdfjs-dist";
import workerUrl from "pdfjs-dist/build/pdf.worker.min.mjs?url";
import {ArrowLeft,ChevronLeft,ChevronRight,Minus,Plus,BookOpen,ListTree,Search,Bookmark,BookmarkPlus,PanelLeftClose,Maximize,NotebookPen} from "lucide-react";
GlobalWorkerOptions.workerSrc=workerUrl;
type Props={book:{book_id:string;title:string};close:()=>void;onExpired:()=>void};
type OutlineNode=NonNullable<Awaited<ReturnType<PDFDocumentProxy["getOutline"]>>>[number];
type OutlineEntry={title:string;depth:number;dest:OutlineNode["dest"]};
type SearchHit={page:number;excerpt:string};
type Panel="outline"|"search"|"bookmarks"|"notes"|null;
type Note={page:number;text:string};
type Study={page:number;bookmarks:number[];notes:Note[]};
function flattenOutline(nodes:OutlineNode[],depth=0,out:OutlineEntry[]=[]):OutlineEntry[]{
  if(depth>20)return out;
  for(const n of nodes){if(out.length>=500)break;
    out.push({title:n.title||"İsimsiz bölüm",depth,dest:n.dest});
    if(n.items.length)flattenOutline(n.items,depth+1,out);
  }
  return out;
}
function normalizeText(s:string){return s.normalize("NFKC").toLocaleLowerCase("tr").replace(/\s+/g," ").trim();}
const errorText=(e:unknown)=>typeof e==="string"?e:"PDF görüntülenemedi. Yeniden açmayı deneyin.";
export default function Reader({book,close,onExpired}:Props){
  const [doc,setDoc]=useState<PDFDocumentProxy|null>(null);
  const [page,setPage]=useState(1),[draft,setDraft]=useState("1"),[zoom,setZoom]=useState(1);
  const [error,setError]=useState(""),[loading,setLoading]=useState(true),[rendering,setRendering]=useState(false);
  const [panel,setPanel]=useState<Panel>("outline"),[outline,setOutline]=useState<OutlineEntry[]>([]);
  const [outlineBusy,setOutlineBusy]=useState(false),[outlineError,setOutlineError]=useState("");
  const [search,setSearch]=useState(""),[hits,setHits]=useState<SearchHit[]>([]),[scanned,setScanned]=useState(0),[searching,setSearching]=useState(false),[searchError,setSearchError]=useState("");
  const [bookmarks,setBookmarks]=useState<number[]>([]),[notes,setNotes]=useState<Note[]>([]);
  const [release,setRelease]=useState(""),[studyReady,setStudyReady]=useState(false),[studyError,setStudyError]=useState("");
  const [drafts,setDrafts]=useState<Record<number,string>>({}),[saving,setSaving]=useState(false),[closing,setClosing]=useState(false),[confirmClose,setConfirmClose]=useState(false);
  const queue=useRef<Promise<void>>(Promise.resolve()),aliveRef=useRef(true);
  useEffect(()=>{aliveRef.current=true;return()=>{aliveRef.current=false}},[]);
  const noteText=drafts[page]??notes.find(n=>n.page===page)?.text??"";
  const dirty=Object.entries(drafts).some(([n,t])=>t!==(notes.find(x=>x.page===Number(n))?.text??""));
  function studyFailure(e:unknown){if(!aliveRef.current)return;setStudyError(errorText(e));if(typeof e==="string"&&e.startsWith("Oturum sona erdi"))onExpired()}
  function enqueue(p:number,kind:string,enabled?:boolean,text?:string):Promise<Study>{
    const result=queue.current.then(()=>invoke<Study>("save_study",{bookId:book.book_id,release,page:p,kind,enabled:enabled??null,text:text??null}));
    queue.current=result.then(()=>{},()=>{});
    return result;
  }
  useEffect(()=>{
    if(!studyReady||!doc)return;
    const t=window.setTimeout(()=>{void enqueue(page,"position").catch(studyFailure)},250);
    return()=>window.clearTimeout(t);
  },[page,release,studyReady,doc]);
  async function closeReader(discard=false){
    if(closing)return;
    if(dirty&&!discard){setConfirmClose(true);setPanel("notes");return}
    setClosing(true);
    try{if(studyReady&&doc)await enqueue(page,"position");else await queue.current;close()}
    catch(e){studyFailure(e);setClosing(false)}
  }
  async function saveNote(){
    if(!studyReady||saving||closing)return;
    const p=page,t=noteText;setSaving(true);setStudyError("");
    try{const result=await enqueue(p,"note",undefined,t);if(aliveRef.current){setNotes(result.notes);setDrafts(old=>{const next={...old};delete next[p];return next});setConfirmClose(false)}}
    catch(e){studyFailure(e)}finally{if(aliveRef.current)setSaving(false)}
  }
  const [fit,setFit]=useState(false),[available,setAvailable]=useState(0);
  const searchGeneration=useRef(0),searchInput=useRef<HTMLInputElement>(null);
  const canvasRef=useRef<HTMLCanvasElement>(null), scrollRef=useRef<HTMLDivElement>(null);
  const renderRef=useRef<RenderTask|null>(null);
  const changePage=(n:number)=>{if(doc&&Number.isFinite(n))setPage(Math.max(1,Math.min(doc.numPages,Math.trunc(n))))};
  useEffect(()=>{
    const el=scrollRef.current;if(!el)return;
    const update=()=>{const s=getComputedStyle(el);setAvailable(Math.max(100,el.clientWidth-parseFloat(s.paddingLeft)-parseFloat(s.paddingRight)))};
    const ro=new ResizeObserver(update);ro.observe(el);update();return()=>ro.disconnect();
  },[panel]);
  useEffect(()=>{
    if(!doc)return;
    let alive=true;setOutlineBusy(true);setOutlineError("");
    doc.getOutline().then(items=>{if(alive)setOutline(flattenOutline(items??[]))})
      .catch(()=>{if(alive)setOutlineError("İçindekiler okunamadı.")})
      .finally(()=>{if(alive)setOutlineBusy(false)});
    return()=>{alive=false;searchGeneration.current++};
  },[doc]);
  async function goToOutline(entry:OutlineEntry){
    if(!doc||!entry.dest)return;
    try{
      const dest=typeof entry.dest==="string"?await doc.getDestination(entry.dest):entry.dest;
      if(!dest?.length)throw Error("Destination unavailable");
      const ref=dest[0];
      const index=typeof ref==="number"?ref:await doc.getPageIndex(ref);
      if(!Number.isInteger(index)||index<0||index>=doc.numPages)throw Error("Invalid page");
      changePage(index+1);setOutlineError("");
    }catch{setOutlineError("Bu bölümün sayfa hedefi çözümlenemedi.")}
  }
  function stopSearch(){searchGeneration.current++;setSearching(false)}
  async function runSearch(e:React.FormEvent){
    e.preventDefault();if(!doc)return;
    const q=normalizeText(search);
    if(q.length<2){setSearchError("En az iki karakter girin.");return}
    const generation=++searchGeneration.current;
    setHits([]);setScanned(0);setSearching(true);setSearchError("");
    let found=0;
    try{
      for(let n=1;n<=doc.numPages;n++){
        if(generation!==searchGeneration.current)return;
        const p=await doc.getPage(n);
        const content=await p.getTextContent();
        if(generation!==searchGeneration.current)return;
        const text=normalizeText(content.items.map(i=>"str" in i?i.str:"").join(" "));
        const index=text.indexOf(q);
        if(index!==-1){
          const excerpt=(index>45?"…":"")+text.slice(Math.max(0,index-45),index+q.length+85)+(index+q.length+85<text.length?"…":"");
          setHits(old=>[...old,{page:n,excerpt}]);found++;
        }
        setScanned(n);
        if(found>=200){setSearchError("İlk 200 eşleşen sayfa gösteriliyor. Aramayı daraltabilirsiniz.");break}
      }
    }catch{if(generation===searchGeneration.current)setSearchError("Arama tamamlanamadı.")}
    finally{if(generation===searchGeneration.current)setSearching(false)}
  }
  async function toggleBookmark(){
    if(!studyReady||saving||closing)return;
    setSaving(true);setStudyError("");
    try{const result=await enqueue(page,"bookmark",!bookmarks.includes(page));if(aliveRef.current)setBookmarks(result.bookmarks)}
    catch(e){studyFailure(e)}finally{if(aliveRef.current)setSaving(false)}
  }
  useEffect(()=>{setDraft(String(page));scrollRef.current?.scrollTo(0,0)},[page]);
  useEffect(()=>{
    let alive=true;
    let task:ReturnType<typeof getDocument>|undefined;
    setLoading(true);setError("");setDoc(null);
    (async()=>{
      try{
        const raw=await invoke<ArrayBuffer>("read_book",{bookId:book.book_id});
        if(!alive)return;
        const bytes=new Uint8Array(raw);
        const hash=new TextDecoder().decode(bytes.subarray(0,64));
        if(!/^[a-f0-9]{64}$/.test(hash)||bytes.length<69)throw Error("Invalid reader envelope");
        task=getDocument({data:bytes.slice(64),enableXfa:false,useWasm:false});
        const pdf=await task.promise;
        if(!alive)return;
        setRelease(hash);
        try{
          const study=await invoke<Study>("load_study",{bookId:book.book_id,release:hash});
          if(!alive)return;
          setPage(Math.max(1,Math.min(pdf.numPages,study.page)));
          setBookmarks(study.bookmarks.filter(n=>n>=1&&n<=pdf.numPages));
          setNotes(study.notes.filter(n=>n.page>=1&&n.page<=pdf.numPages));
          setStudyReady(true);
        }catch(e){if(alive)studyFailure(e)}
        if(alive)setDoc(pdf);
      }catch(e){if(alive){setError(errorText(e));if(typeof e==="string"&&e.startsWith("Oturum sona erdi"))onExpired();}}
      finally{if(alive)setLoading(false);}
    })();
    return()=>{alive=false;renderRef.current?.cancel();void task?.destroy().catch(()=>{});};
  },[book.book_id,onExpired]);
  useEffect(()=>{
    if(!doc)return;
    let active=true;
    let current:RenderTask|undefined;
    setRendering(true);setError("");
    (async()=>{
      try{
        const old=renderRef.current;
        if(old){old.cancel();await old.promise.catch(()=>{});}
        if(!active)return;
        const p=await doc.getPage(page);
        if(!active)return;
        const canvas=canvasRef.current;
        if(!canvas)throw Error("Canvas unavailable");
        const base=p.getViewport({scale:1});
        const ratio=Math.min(window.devicePixelRatio||1,2);
        const desired=fit&&available>0?available/base.width:zoom;
        const scale=Math.min(desired,Math.sqrt(16000000/(base.width*base.height*ratio*ratio)));
        const vp=p.getViewport({scale});
        canvas.width=Math.ceil(vp.width*ratio);canvas.height=Math.ceil(vp.height*ratio);
        canvas.style.width=vp.width+"px";canvas.style.height=vp.height+"px";
        const ctx=canvas.getContext("2d",{alpha:false});
        if(!ctx)throw Error("Canvas unavailable");
        current=p.render({canvas,canvasContext:ctx,viewport:vp,transform:ratio===1?undefined:[ratio,0,0,ratio,0,0]});
        renderRef.current=current;
        await current.promise;
      }catch(e){if(active)setError(errorText(e));}
      finally{if(active)setRendering(false);}
    })();
    return()=>{active=false;current?.cancel();};
  },[doc,page,zoom,fit,fit?available:0]);
  useEffect(()=>{
    function key(e:KeyboardEvent){if(!doc)return;
      if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="f"){e.preventDefault();setPanel("search");requestAnimationFrame(()=>searchInput.current?.focus());return;}
      if(e.target instanceof HTMLInputElement||e.target instanceof HTMLTextAreaElement||e.ctrlKey||e.altKey||e.metaKey)return;
      if(e.key==="ArrowRight"||e.key==="PageDown"){e.preventDefault();setPage(p=>Math.min(doc.numPages,p+1));}
      if(e.key==="ArrowLeft"||e.key==="PageUp"){e.preventDefault();setPage(p=>Math.max(1,p-1));}}
    window.addEventListener("keydown",key);return()=>window.removeEventListener("keydown",key);
  },[doc]);
  return <section className="reader">
    <header className="reader-toolbar"><button className="icon-button" onClick={()=>void closeReader()} disabled={closing||saving} title="Kütüphaneye dön" aria-label="Kütüphaneye dön"><ArrowLeft/></button><div className="reader-title"><strong>{book.title}</strong><small>{book.book_id} · Çevrimiçi okuma</small></div><span className="spacer"/><button className="icon-button" disabled={!doc||page<=1} onClick={()=>changePage(page-1)} aria-label="Önceki sayfa"><ChevronLeft/></button>
      <form className="reader-page" onSubmit={e=>{e.preventDefault();changePage(Number(draft));setDraft(String(Math.max(1,Math.min(doc?.numPages??1,Number(draft)||1))))}}><input aria-label="Sayfa numarası" inputMode="numeric" value={draft} disabled={!doc} onChange={e=>setDraft(e.target.value.replace(/\D/g,"").slice(0,6))}/><span>/ {doc?.numPages??"—"}</span></form>
      <button className="icon-button" disabled={!doc||page>=doc.numPages} onClick={()=>changePage(page+1)} aria-label="Sonraki sayfa"><ChevronRight/></button><span className="toolbar-separator"/><button className="icon-button" disabled={!doc||(!fit&&zoom<=.5)} onClick={()=>{setFit(false);setZoom(z=>Math.max(.5,z-.25))}} aria-label="Uzaklaştır"><Minus/></button><span className="zoom-label">{fit?"Sığdır":Math.round(zoom*100)+"%"}</span><button className="icon-button" disabled={!doc||(!fit&&zoom>=2.5)} onClick={()=>{setFit(false);setZoom(z=>Math.min(2.5,z+.25))}} aria-label="Yakınlaştır"><Plus/></button><button className="icon-button" aria-label="Genişliğe sığdır" title="Genişliğe sığdır" aria-pressed={fit} disabled={!doc} onClick={()=>setFit(v=>!v)}><Maximize size={18}/></button></header>
    <div style={{display:"grid",gridTemplateColumns:panel?"minmax(230px,270px) minmax(0,1fr)":"44px minmax(0,1fr)",minHeight:0,minWidth:0,overflow:"hidden"}}>
    <aside style={{background:"var(--surface)",borderRight:"1px solid var(--line)",display:"flex",flexDirection:"column",minHeight:0,minWidth:0}}>
      <nav aria-label="Okuyucu araçları" style={{display:"flex",flexDirection:panel?"row":"column",gap:4,padding:4,borderBottom:"1px solid var(--line)"}}>
        <button className="icon-button" aria-label="İçindekiler" title="İçindekiler" aria-pressed={panel==="outline"} onClick={()=>setPanel(p=>p==="outline"?null:"outline")}><ListTree size={18}/></button>
        <button className="icon-button" aria-label="Kitapta ara" title="Kitapta ara (Ctrl+F)" aria-pressed={panel==="search"} onClick={()=>{setPanel("search");requestAnimationFrame(()=>searchInput.current?.focus())}}><Search size={18}/></button>
        <button className="icon-button" aria-label="Yer imleri" title="Yer imleri" aria-pressed={panel==="bookmarks"} onClick={()=>setPanel(p=>p==="bookmarks"?null:"bookmarks")}><Bookmark size={18}/></button>
        <button className="icon-button" aria-label="Notlar" title="Notlar" aria-pressed={panel==="notes"} onClick={()=>setPanel(p=>p==="notes"?null:"notes")}><NotebookPen size={18}/></button>
        {panel&&<button className="icon-button" aria-label="Paneli kapat" title="Paneli kapat" onClick={()=>setPanel(null)}><PanelLeftClose size={18}/></button>}
      </nav>
      {panel&&<div style={{padding:12,overflow:"auto",minHeight:0,display:"flex",flexDirection:"column",gap:8}}>
      {panel==="outline"&&<><h3 style={{fontSize:14}}>İçindekiler</h3>{outlineBusy&&<p className="small">Bölümler okunuyor…</p>}{outlineError&&<div role="alert" className="error">{outlineError}</div>}{doc&&!outlineBusy&&!outline.length&&<p className="small">Bu PDF'de gömülü içindekiler bulunamadı.</p>}{outline.map((item,i)=><button className="nav" key={i} disabled={!item.dest} onClick={()=>void goToOutline(item)} style={{whiteSpace:"normal",overflowWrap:"anywhere",fontSize:12,paddingLeft:8+Math.min(item.depth,6)*12}}>{item.title}</button>)}</>}
      {panel==="search"&&<><h3 style={{fontSize:14}}>Kitapta ara</h3><form onSubmit={runSearch} style={{display:"grid",gap:6}}><input ref={searchInput} aria-label="Aranacak metin" placeholder="Kelime veya ifade" value={search} maxLength={120} onChange={e=>{stopSearch();setSearch(e.target.value);setHits([]);setScanned(0);setSearchError("")}} style={{width:"100%",minWidth:0,padding:9,border:"1px solid var(--line)",borderRadius:6,background:"var(--bg)",color:"var(--text)"}}/><button className="primary" disabled={!doc||searching} type="submit">Ara</button></form>{searching&&<button className="secondary" onClick={stopSearch}>Aramayı durdur</button>}{doc&&scanned>0&&<p className="small" role="status">{scanned}/{doc.numPages} sayfa · {hits.length} eşleşen sayfa</p>}{searchError&&<p className="small" role="status">{searchError}</p>}{doc&&!searching&&scanned===doc.numPages&&!hits.length&&<p className="small">Eşleşme bulunamadı.</p>}{hits.map(h=><button className="nav" key={h.page} onClick={()=>changePage(h.page)} style={{display:"grid",whiteSpace:"normal",gap:4,textAlign:"left",fontSize:12,overflowWrap:"anywhere"}}><strong>Sayfa {h.page}</strong><span className="muted">{h.excerpt}</span></button>)}</>}
      {panel==="bookmarks"&&<><h3 style={{fontSize:14}}>Yer imleri</h3><p className="small">Bu hesap ve kitap sürümü için cihazda saklanır.</p><button className="primary" disabled={!doc||!studyReady||saving||closing} onClick={()=>void toggleBookmark()}><BookmarkPlus size={16}/>{bookmarks.includes(page)?"Bu sayfayı kaldır":"Bu sayfayı işaretle"}</button>{bookmarks.map(n=><button key={n} className="nav" onClick={()=>changePage(n)}><Bookmark size={16}/> Sayfa {n}</button>)}</>}
      {panel==="notes"&&<><h3 style={{fontSize:14}}>Kişisel notlar</h3><p className="small">Sayfa {page} · Bu cihazda saklanır.</p><textarea aria-label="Sayfa notu" value={noteText} maxLength={4000} disabled={!doc||!studyReady||saving||closing} onChange={e=>setDrafts(old=>({...old,[page]:e.target.value}))} style={{width:"100%",minHeight:130,resize:"vertical",padding:10,border:"1px solid var(--line)",borderRadius:8,background:"var(--bg)",color:"var(--text)",font:"inherit",fontSize:13}}/><button className="primary" disabled={!studyReady||saving||closing} onClick={()=>void saveNote()}>{saving?"Kaydediliyor…":"Notu kaydet"}</button><p className="small">Notu silmek için metni temizleyip kaydet.</p>{notes.map(n=><button key={n.page} className="nav" onClick={()=>changePage(n.page)} style={{display:"grid",whiteSpace:"normal",fontSize:12,overflowWrap:"anywhere"}}><strong>Sayfa {n.page}</strong><span className="muted">{n.text.slice(0,100)}</span></button>)}</>}
      {studyError&&<div className="error" role="alert">{studyError}</div>}
      </div>}
    </aside>
    <div className="reader-scroll" ref={scrollRef} aria-busy={loading||rendering}>{confirmClose&&<div className="notice" role="alert">Kaydedilmemiş notların var. Notları kaydet veya <button className="secondary" onClick={()=>void closeReader(true)} disabled={closing||saving}>Kaydetmeden dön</button><button className="secondary" onClick={()=>setConfirmClose(false)}>Okumaya devam et</button></div>}{!studyReady&&doc&&studyError&&<div className="error" role="alert">Çalışma alanı kullanılamıyor: {studyError}</div>}{studyReady&&studyError&&<div className="error" role="alert">{studyError} <button className="secondary" onClick={()=>void closeReader(true)}>Yeniden kaydet ve dön</button></div>}
      {loading&&<div className="empty"><BookOpen size={34}/><h3>Kitap doğrulanıyor…</h3><p>Güvenli bağlantı üzerinden hazırlanıyor.</p></div>}
      {error&&<div role="alert" className="error">{error}</div>}
      {doc&&<canvas ref={canvasRef} aria-label={`PDF sayfa ${page}`} className="pdf-page"/>}
    </div></div><footer className="status"><span>{rendering?"Sayfa hazırlanıyor…":dirty?"Kaydedilmemiş not var":studyReady?"Yerel çalışma alanı · Staging":"Bellek içi okuyucu · Staging"}</span><span>{doc? page+" / "+doc.numPages:""}</span></footer>
  </section>
}

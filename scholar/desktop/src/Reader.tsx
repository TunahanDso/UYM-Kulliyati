import {useEffect,useRef,useState} from "react";
import {invoke} from "@tauri-apps/api/core";
import {getDocument,GlobalWorkerOptions,type PDFDocumentProxy,type RenderTask} from "pdfjs-dist";
import workerUrl from "pdfjs-dist/build/pdf.worker.min.mjs?url";
import {ArrowLeft,ChevronLeft,ChevronRight,Minus,Plus,BookOpen} from "lucide-react";
GlobalWorkerOptions.workerSrc=workerUrl;
type Props={book:{book_id:string;title:string};close:()=>void;onExpired:()=>void};
const errorText=(e:unknown)=>typeof e==="string"?e:"PDF görüntülenemedi. Yeniden açmayı deneyin.";
export default function Reader({book,close,onExpired}:Props){
  const [doc,setDoc]=useState<PDFDocumentProxy|null>(null);
  const [page,setPage]=useState(1),[draft,setDraft]=useState("1"),[zoom,setZoom]=useState(1);
  const [error,setError]=useState(""),[loading,setLoading]=useState(true),[rendering,setRendering]=useState(false);
  const canvasRef=useRef<HTMLCanvasElement>(null), scrollRef=useRef<HTMLDivElement>(null);
  const renderRef=useRef<RenderTask|null>(null);
  const changePage=(n:number)=>{if(doc&&Number.isFinite(n))setPage(Math.max(1,Math.min(doc.numPages,Math.trunc(n))))};
  useEffect(()=>{setDraft(String(page));scrollRef.current?.scrollTo(0,0)},[page]);
  useEffect(()=>{
    let alive=true;
    let task:ReturnType<typeof getDocument>|undefined;
    setLoading(true);setError("");setDoc(null);
    (async()=>{
      try{
        const raw=await invoke<ArrayBuffer>("read_book",{bookId:book.book_id});
        if(!alive)return;
        task=getDocument({data:new Uint8Array(raw),isEvalSupported:false,enableXfa:false,useWasm:false});
        const pdf=await task.promise;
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
        const scale=Math.min(zoom*1.1,Math.sqrt(16000000/(base.width*base.height*ratio*ratio)));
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
  },[doc,page,zoom]);
  useEffect(()=>{
    function key(e:KeyboardEvent){if(!doc||e.target instanceof HTMLInputElement||e.ctrlKey||e.altKey||e.metaKey)return;
      if(e.key==="ArrowRight"||e.key==="PageDown"){e.preventDefault();setPage(p=>Math.min(doc.numPages,p+1));}
      if(e.key==="ArrowLeft"||e.key==="PageUp"){e.preventDefault();setPage(p=>Math.max(1,p-1));}}
    window.addEventListener("keydown",key);return()=>window.removeEventListener("keydown",key);
  },[doc]);
  return <section className="reader">
    <header className="reader-toolbar"><button className="icon-button" onClick={close} title="Kütüphaneye dön" aria-label="Kütüphaneye dön"><ArrowLeft/></button><div className="reader-title"><strong>{book.title}</strong><small>{book.book_id} · Çevrimiçi okuma</small></div><span className="spacer"/><button className="icon-button" disabled={!doc||page<=1} onClick={()=>changePage(page-1)} aria-label="Önceki sayfa"><ChevronLeft/></button>
      <form className="reader-page" onSubmit={e=>{e.preventDefault();changePage(Number(draft));setDraft(String(Math.max(1,Math.min(doc?.numPages??1,Number(draft)||1))))}}><input aria-label="Sayfa numarası" inputMode="numeric" value={draft} disabled={!doc} onChange={e=>setDraft(e.target.value.replace(/\D/g,"").slice(0,6))}/><span>/ {doc?.numPages??"—"}</span></form>
      <button className="icon-button" disabled={!doc||page>=doc.numPages} onClick={()=>changePage(page+1)} aria-label="Sonraki sayfa"><ChevronRight/></button><span className="toolbar-separator"/><button className="icon-button" disabled={!doc||zoom<=.5} onClick={()=>setZoom(z=>Math.max(.5,z-.25))} aria-label="Uzaklaştır"><Minus/></button><span className="zoom-label">{Math.round(zoom*100)}%</span><button className="icon-button" disabled={!doc||zoom>=2.5} onClick={()=>setZoom(z=>Math.min(2.5,z+.25))} aria-label="Yakınlaştır"><Plus/></button></header>
    <div className="reader-scroll" ref={scrollRef} aria-busy={loading||rendering}>
      {loading&&<div className="empty"><BookOpen size={34}/><h3>Kitap doğrulanıyor…</h3><p>Güvenli bağlantı üzerinden hazırlanıyor.</p></div>}
      {error&&<div role="alert" className="error">{error}</div>}
      {doc&&<canvas ref={canvasRef} aria-label={`PDF sayfa ${page}`} className="pdf-page"/>}
    </div><footer className="status"><span>{rendering?"Sayfa hazırlanıyor…":"Bellek içi okuyucu · Staging"}</span><span>{doc? page+" / "+doc.numPages:""}</span></footer>
  </section>
}

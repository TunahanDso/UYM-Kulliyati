import {useEffect,useRef,useState} from "react";
import type {PDFDocumentProxy,RenderTask} from "pdfjs-dist";
import {Bookmark,NotebookPen,ChevronLeft,ChevronRight} from "lucide-react";
const BATCH=12;
type Props={doc:PDFDocumentProxy;page:number;bookmarks:number[];notes:number[];go:(n:number)=>void};
export default function ReaderThumbnails({doc,page,bookmarks,notes,go}:Props){
 const [batch,setBatch]=useState(Math.floor((page-1)/BATCH)),[failed,setFailed]=useState<number[]>([]),[retry,setRetry]=useState(0);
 const [ready,setReady]=useState<number[]>([]);
 const canvases=useRef<Record<number,HTMLCanvasElement|null>>({});
 const lastBatch=Math.max(0,Math.ceil(doc.numPages/BATCH)-1);
 useEffect(()=>{setBatch(Math.floor((page-1)/BATCH))},[page,doc]);
 const start=batch*BATCH+1,end=Math.min(start+BATCH-1,doc.numPages);
 useEffect(()=>{
  let active=true;let task:RenderTask|undefined;
  setReady([]);setFailed([]);
  (async()=>{for(let n=start;n<=end;n++){
   if(!active)return;
   try{const p=await doc.getPage(n);if(!active)return;
    const canvas=canvases.current[n];if(!canvas)continue;
    const base=p.getViewport({scale:1});
    const viewport=p.getViewport({scale:Math.min(130/base.width,180/base.height,1)});
    canvas.width=Math.ceil(viewport.width);canvas.height=Math.ceil(viewport.height);
    const ctx=canvas.getContext("2d",{alpha:false});if(!ctx)throw Error("Canvas");
    task=p.render({canvas,canvasContext:ctx,viewport});await task.promise;task=undefined;
    if(active)setReady(old=>[...old,n]);
   }catch{if(active)setFailed(old=>[...old,n])}
  }})();
  return()=>{active=false;task?.cancel()};
 },[doc,start,end,retry]);
 return <div className="thumbnail-panel"><div className="thumbnail-heading"><h3>Sayfalar</h3><button className="compact-button" onClick={()=>setBatch(Math.floor((page-1)/BATCH))}>Geçerli sayfa</button></div>
 <div className="thumbnail-pager"><button className="icon-button" title="Önceki sayfa grubu" aria-label="Önceki sayfa grubu" disabled={batch===0} onClick={()=>setBatch(b=>Math.max(0,b-1))}><ChevronLeft size={16}/></button><span>{start}–{end} / {doc.numPages}</span><button className="icon-button" title="Sonraki sayfa grubu" aria-label="Sonraki sayfa grubu" disabled={batch===lastBatch} onClick={()=>setBatch(b=>Math.min(lastBatch,b+1))}><ChevronRight size={16}/></button></div>
 <div className="thumbnail-grid" key={start}>{Array.from({length:end-start+1},(_,i)=>start+i).map(n=><button key={n} className={"thumbnail-card"+(n===page?" selected":"")} aria-current={n===page?"page":undefined} aria-label={"Sayfa "+n} onClick={()=>go(n)}><div className="thumbnail-sheet"><canvas ref={el=>{canvases.current[n]=el}} style={{visibility:ready.includes(n)?"visible":"hidden"}}/>{!ready.includes(n)&&<span>{failed.includes(n)?"Önizleme yok":"…"} </span>}</div><div className="thumbnail-caption"><span>{n}</span>{bookmarks.includes(n)&&<Bookmark size={12}/>} {notes.includes(n)&&<NotebookPen size={12}/>}</div></button>)}</div>
 {failed.length>0&&<button className="compact-button" onClick={()=>setRetry(v=>v+1)}>Önizlemeleri tekrar dene</button>}
 <p className="small">12 sayfalık gruplar · Yerel PDF önizlemesi</p></div>
}

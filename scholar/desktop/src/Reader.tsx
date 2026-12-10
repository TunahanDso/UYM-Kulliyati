import {useEffect,useRef,useState} from "react";
import {invoke} from "@tauri-apps/api/core";
import {getDocument,GlobalWorkerOptions,type PDFDocumentProxy,type RenderTask} from "pdfjs-dist";
import workerUrl from "pdfjs-dist/build/pdf.worker.min.mjs?url";
import {ArrowLeft,ChevronLeft,ChevronRight,Minus,Plus,BookOpen,ListTree,Search,Bookmark,BookmarkPlus,PanelLeftClose,Maximize,NotebookPen,MapPin,Focus,Timer,Trash2,Images,Save,FlaskConical,Headphones,Sparkles,ScanLine} from "lucide-react";
import {FocusTimer,type PlannerModel} from "./Planner";
import {MarkupLayer,MarkupTools,type Mark,type Tool} from "./Markup";
import ReaderThumbnails from "./ReaderThumbnails";
import {StudyDock,type StudyTab} from "./ScholarExperience";
import {RegionHotspots,RegionSelection,RegionViewer} from "./ReaderRegionViewer";
import {ReaderAudioTransport,type ReaderAudioAsset} from "./ReaderAudioTransport";
import {scanEditorialCanvas,scanNativeMaterials,snapshotPage,animatePageTurn,motionAllowed,type BoxRegion} from "./readerRegions";
import {advanceWheel,emptyWheelState,type ReaderMode,type PageIntent} from "./readerNavigation";
import {pageMaterials,type LivingPackage} from "./livingPackage";
import {NativeReadingPage} from "./NativeReadingPage";
GlobalWorkerOptions.workerSrc=workerUrl;
type Props={book:{book_id:string;title:string};close:()=>void;onExpired:()=>void;timer:PlannerModel;audioAsset?:ReaderAudioAsset};
type OutlineNode=NonNullable<Awaited<ReturnType<PDFDocumentProxy["getOutline"]>>>[number];
type OutlineEntry={title:string;depth:number;dest:OutlineNode["dest"]};
type SearchHit={page:number;excerpt:string};
type Panel="outline"|"search"|"bookmarks"|"notes"|"thumbnails"|null;
type Anchor={x:number;y:number};
type Note={page:number;text:string;x:number|null;y:number|null};
type Study={page:number;bookmarks:number[];notes:Note[]};
type MarkState={present:Mark[];saved:Mark[];past:Mark[][];future:Mark[][]};
const sameMarks=(a:Mark[],b:Mark[])=>a===b||JSON.stringify(a)===JSON.stringify(b);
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
export default function Reader({book,close,onExpired,timer,audioAsset}:Props){
  const [doc,setDoc]=useState<PDFDocumentProxy|null>(null);
  const [page,setPage]=useState(1),[draft,setDraft]=useState("1"),[zoom,setZoom]=useState(1);
  const [audioRate,setAudioRate]=useState("1");
  const [regions,setRegions]=useState<BoxRegion[]>([]),[regionView,setRegionView]=useState<BoxRegion|null>(null),[regionSelect,setRegionSelect]=useState(false);
  const [readerMode,setReaderMode]=useState<ReaderMode>(()=>{try{return localStorage.getItem("uym.reader.mode")==="live"?"live":"pdf"}catch{return "pdf"}});
  function switchReaderMode(mode:ReaderMode){setReaderMode(mode);setRegionSelect(false);setRegionView(null);try{localStorage.setItem("uym.reader.mode",mode)}catch{}}
  const turnCleanup=useRef<(()=>void)|null>(null),completeCanvas=useRef(false);
  const [error,setError]=useState(""),[loading,setLoading]=useState(true),[rendering,setRendering]=useState(false);
  const [panel,setPanel]=useState<Panel>("outline"),[outline,setOutline]=useState<OutlineEntry[]>([]);
  const [outlineBusy,setOutlineBusy]=useState(false),[outlineError,setOutlineError]=useState("");
  const [search,setSearch]=useState(""),[hits,setHits]=useState<SearchHit[]>([]),[scanned,setScanned]=useState(0),[searching,setSearching]=useState(false),[searchError,setSearchError]=useState("");
  const [showTimer,setShowTimer]=useState(false);
  const [studyTab,setStudyTab]=useState<StudyTab|null>(null);
  function openStudy(tab:StudyTab){setStudyTab(old=>old===tab?null:tab);setFocus(false);setPanel(null)}
  const [tool,setTool]=useState<Tool>("read"),[inkColor,setInkColor]=useState("#2463eb"),[inkWidth,setInkWidth]=useState(3);
  const [markup,setMarkup]=useState<Record<number,MarkState>>({}),[markupBusy,setMarkupBusy]=useState(false),[markupError,setMarkupError]=useState("");
  const markState=markup[page];
  const markDirty=Object.values(markup).some(m=>!sameMarks(m.present,m.saved));
  const pan=useRef<{id:number;x:number;y:number;left:number;top:number}|null>(null),panClick=useRef(false),lastAnimatedPage=useRef(0);
  const [panning,setPanning]=useState(false),[ctrlHeld,setCtrlHeld]=useState(false),[jump,setJump]=useState<number|null>(null);
  const zoomActual=useRef(1),wheelGate=useRef(emptyWheelState()),pageIntent=useRef<PageIntent|null>(null),pagePending=useRef(false);
  const [sideWidth,setSideWidth]=useState(280),[focus,setFocus]=useState(false),[pinMode,setPinMode]=useState(false),[anchors,setAnchors]=useState<Record<number,Anchor>>({});
  const [bookmarks,setBookmarks]=useState<number[]>([]),[notes,setNotes]=useState<Note[]>([]);
  const [living,setLiving]=useState<LivingPackage|null>(null);
  const [release,setRelease]=useState(""),[studyReady,setStudyReady]=useState(false),[studyError,setStudyError]=useState("");
  const [drafts,setDrafts]=useState<Record<number,string>>({}),[saving,setSaving]=useState(false),[closing,setClosing]=useState(false),[confirmClose,setConfirmClose]=useState(false);
  const matchedLiving=living&&living.book_id===book.book_id&&living.pdf_sha256===release&&living.pages===doc?.numPages?living:null;
  const materials=pageMaterials(matchedLiving,page,regions);
  const [nativeFailed,setNativeFailed]=useState<string[]>([]);
  const nativeKey=release+":"+page;
  const nativeContent=matchedLiving?.reading_pages?.find(p=>p.page===page&&p.coverage==="complete_reviewed");
  const nativeVisible=readerMode==="live"&&!!nativeContent&&!nativeFailed.includes(nativeKey)&&tool==="read"&&!pinMode&&!regionSelect&&!markState?.present.length&&!anchors[page]&&!notes.some(n=>n.page===page&&n.x!=null&&n.y!=null)&&!!markState;
  function failNative(){setNativeFailed(old=>old.includes(nativeKey)?old:[...old,nativeKey])}
  useEffect(()=>{let active=true;setLiving(null);if(!release||readerMode!=="live")return;void invoke<LivingPackage|null>("read_living_package",{bookId:book.book_id,release}).then(pack=>{if(active&&pack?.book_id===book.book_id&&pack.pdf_sha256===release)setLiving(pack)}).catch(()=>{});return()=>{active=false}},[book.book_id,release,readerMode]);
  const queue=useRef<Promise<void>>(Promise.resolve()),aliveRef=useRef(true);
  useEffect(()=>{aliveRef.current=true;return()=>{aliveRef.current=false}},[]);
  const noteText=drafts[page]??notes.find(n=>n.page===page)?.text??"";
  const savedNote=notes.find(n=>n.page===page);
  const pin=anchors[page]??(savedNote?.x!=null&&savedNote.y!=null?{x:savedNote.x,y:savedNote.y}:null);
  const dirty=markDirty||Object.keys(anchors).length>0||Object.entries(drafts).some(([n,t])=>t!==(notes.find(x=>x.page===Number(n))?.text??""));
  function studyFailure(e:unknown){if(!aliveRef.current)return;setStudyError(errorText(e));if(typeof e==="string"&&e.startsWith("Oturum sona erdi"))onExpired()}
  function enqueue(p:number,kind:string,enabled?:boolean,text?:string,anchor?:Anchor):Promise<Study>{
    const result=queue.current.then(()=>invoke<Study>("save_study",{bookId:book.book_id,release,page:p,kind,enabled:enabled??null,text:text??null,x:anchor?.x??null,y:anchor?.y??null}));
    queue.current=result.then(()=>{},()=>{});
    return result;
  }
  useEffect(()=>{
    if(!studyReady||!doc)return;
    const t=window.setTimeout(()=>{void enqueue(page,"position").catch(studyFailure)},250);
    return()=>window.clearTimeout(t);
  },[page,release,studyReady,doc]);
  useEffect(()=>{
    if(!studyReady||!release||!doc||markup[page])return;
    let active=true;setMarkupError("");
    invoke<Mark[]>("load_markup",{bookId:book.book_id,release,page}).then(m=>{if(active&&aliveRef.current)setMarkup(old=>old[page]?old:{...old,[page]:{present:m,saved:m,past:[],future:[]}})}).catch(e=>{if(active){setMarkupError(errorText(e));studyFailure(e)}});
    return()=>{active=false};
  },[studyReady,release,doc,page]);
  function updateMarks(next:Mark[]){setMarkup(old=>{const m=old[page];if(!m||sameMarks(next,m.present))return old;return {...old,[page]:{...m,present:next,past:[...m.past.slice(-19),m.present],future:[]}}});setMarkupError("");}
  function history(redo=false){setMarkup(old=>{const m=old[page];if(!m)return old;const from=redo?m.future:m.past;if(!from.length)return old;return {...old,[page]:{...m,present:from[from.length-1],past:redo?[...m.past.slice(-19),m.present]:m.past.slice(0,-1),future:redo?m.future.slice(0,-1):[...m.future.slice(-19),m.present]}}});setMarkupError("");}
  async function saveMarks(p:number){const m=markup[p];if(!m||markupBusy||!studyReady||!release||sameMarks(m.present,m.saved))return;setMarkupBusy(true);setMarkupError("");const snapshot=m.present;
    const pending=queue.current.then(()=>invoke<void>("save_markup",{bookId:book.book_id,release,page:p,marks:snapshot}));queue.current=pending.then(()=>{},()=>{});
    try{await pending;if(aliveRef.current)setMarkup(old=>old[p]?{...old,[p]:{...old[p],saved:snapshot}}:old)}catch(e){if(aliveRef.current){setMarkupError(errorText(e));studyFailure(e)}}finally{if(aliveRef.current)setMarkupBusy(false)}
  }
  useEffect(()=>{if(markupBusy||markupError||closing||!studyReady)return;const pending=Object.keys(markup).map(Number).find(p=>!sameMarks(markup[p].present,markup[p].saved));if(pending===undefined)return;const t=window.setTimeout(()=>void saveMarks(pending),850);return()=>window.clearTimeout(t)},[markup,markupBusy,markupError,closing,studyReady,release]);
  async function closeReader(discard=false){
    if(closing||markupBusy)return;
    if(dirty&&!discard){setConfirmClose(true);setFocus(false);setPanel("notes");return}
    setClosing(true);
    try{if(studyReady&&doc)await enqueue(page,"position");else await queue.current;close()}
    catch(e){studyFailure(e);setClosing(false)}
  }
  async function saveAllAndClose(){
    if(!studyReady||saving||closing||markupBusy)return;
    setClosing(true);setStudyError("");setMarkupError("");
    try{
      const pages=new Set([...Object.keys(drafts),...Object.keys(anchors)].map(Number));
      for(const p of pages){
        const text=drafts[p]??notes.find(n=>n.page===p)?.text??"";
        // A note pin without text cannot be persisted; require the user to add text or explicitly discard it.
        if(anchors[p]&&!text.trim())throw "Konum işareti olan "+p+". sayfaya not metni ekle veya işareti iptal et.";
        const result=await enqueue(p,"note",undefined,text,anchors[p]);
        if(aliveRef.current){setNotes(result.notes);setDrafts(old=>{const n={...old};delete n[p];return n});setAnchors(old=>{const n={...old};delete n[p];return n})}
      }
      for(const [key,m] of Object.entries(markup)){
        if(sameMarks(m.present,m.saved))continue;
        const p=Number(key),snapshot=m.present;
        const pending=queue.current.then(()=>invoke<void>("save_markup",{bookId:book.book_id,release,page:p,marks:snapshot}));
        queue.current=pending.then(()=>{},()=>{});
        await pending;
        if(aliveRef.current)setMarkup(old=>old[p]?{...old,[p]:{...old[p],saved:snapshot}}:old);
      }
      await enqueue(page,"position");
      if(aliveRef.current)close();
    }catch(e){if(aliveRef.current){studyFailure(e);setClosing(false)}}
  }
  async function saveNote(){
    if(!studyReady||saving||closing)return;
    const p=page,t=noteText;setSaving(true);setStudyError("");
    try{const result=await enqueue(p,"note",undefined,t,anchors[p]);if(aliveRef.current){setNotes(result.notes);setAnchors(old=>{const next={...old};delete next[p];return next});setDrafts(old=>{const next={...old};delete next[p];return next});setConfirmClose(false)}}
    catch(e){studyFailure(e)}finally{if(aliveRef.current)setSaving(false)}
  }
  async function deleteNote(p:number){
    if(!studyReady||saving||closing||!window.confirm("Sayfa "+p+" notu ve konum işareti silinsin mi?"))return;
    setSaving(true);setStudyError("");
    try{const result=await enqueue(p,"note",undefined,"");if(aliveRef.current){setNotes(result.notes);setAnchors(old=>{const n={...old};delete n[p];return n});setDrafts(old=>{const n={...old};delete n[p];return n});}}
    catch(e){studyFailure(e)}finally{if(aliveRef.current)setSaving(false)}
  }
  const [fit,setFit]=useState(false),[available,setAvailable]=useState(0);
  const searchGeneration=useRef(0),searchInput=useRef<HTMLInputElement>(null);
  const canvasRef=useRef<HTMLCanvasElement>(null), scrollRef=useRef<HTMLDivElement>(null);
  const renderRef=useRef<RenderTask|null>(null);
  const changePage=(n:number,source:PageIntent["source"]="direct")=>{if(!doc||!Number.isFinite(n))return;const target=Math.max(1,Math.min(doc.numPages,Math.trunc(n)));if(target===page)return;pageIntent.current={page:target,source,landing:source==="wheel"&&target<page?"bottom":"top"};pagePending.current=true;setRendering(true);setPage(target)};
  useEffect(()=>{
    const el=scrollRef.current;if(!el)return;
    const update=()=>{const s=getComputedStyle(el);setAvailable(Math.max(100,el.clientWidth-parseFloat(s.paddingLeft)-parseFloat(s.paddingRight)))};
    const ro=new ResizeObserver(update);ro.observe(el);update();return()=>ro.disconnect();
  },[panel,focus,sideWidth]);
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
  useEffect(()=>{setDraft(String(page));setPinMode(false);setRegionSelect(false);setRegionView(null);setRegions([])},[page]);
  useEffect(()=>{const el=scrollRef.current;if(!el||!doc)return;
    const wheel=(e:WheelEvent)=>{if(e.ctrlKey||e.metaKey){e.preventDefault();if(document.activeElement instanceof HTMLTextAreaElement&&document.activeElement.closest(".markup-layer"))document.activeElement.blur();const delta=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?el.clientHeight:1);const factor=Math.exp(-Math.max(-150,Math.min(150,delta))*.002);setFit(false);setZoom(z=>Math.max(.5,Math.min(2.5,(fit?zoomActual.current:z)*factor)));return;}
      if(e.shiftKey||Math.abs(e.deltaX)>Math.abs(e.deltaY)||loading||closing||tool!=="read"||pinMode||regionSelect||regionView||!e.deltaY)return;
      const delta=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?el.clientHeight:1),direction=Math.sign(delta);
      const atEdge=direction>0?el.scrollTop+el.clientHeight>=el.scrollHeight-3:el.scrollTop<=3;
      const ready=!rendering&&!pagePending.current;
      const step=advanceWheel(wheelGate.current,performance.now(),delta,atEdge,ready);wheelGate.current=step.state;
      if(!ready||atEdge)e.preventDefault();
      if(step.turn&&page+direction>=1&&page+direction<=doc.numPages)changePage(page+direction,"wheel");
    };el.addEventListener("wheel",wheel,{passive:false});return()=>el.removeEventListener("wheel",wheel);
  },[doc,page,zoom,fit,rendering,loading,closing,tool,pinMode,regionSelect,regionView]);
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
    setRendering(true);setError("");setRegions([]);turnCleanup.current?.();turnCleanup.current=null;
    const prior=lastAnimatedPage.current,intent=pageIntent.current?.page===page?pageIntent.current:null;
    const oldScroll=scrollRef.current,atTop=!oldScroll||oldScroll.scrollTop<=3;
    const previous=!nativeVisible&&intent?.source==="direct"&&atTop&&completeCanvas.current&&prior>0&&Math.abs(page-prior)===1&&motionAllowed()&&canvasRef.current?snapshotPage(canvasRef.current):null;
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
        zoomActual.current=scale;
        const vp=p.getViewport({scale});
        const buffer=document.createElement("canvas");buffer.width=Math.ceil(vp.width*ratio);buffer.height=Math.ceil(vp.height*ratio);
        const ctx=buffer.getContext("2d",{alpha:false});
        if(!ctx)throw Error("Canvas unavailable");
        current=p.render({canvas:buffer,canvasContext:ctx,viewport:vp,transform:ratio===1?undefined:[ratio,0,0,ratio,0,0]});
        renderRef.current=current;
        await current.promise;
        if(!active)return;
        canvas.width=buffer.width;canvas.height=buffer.height;canvas.style.width=vp.width+"px";canvas.style.height=vp.height+"px";
        const target=canvas.getContext("2d",{alpha:false});if(!target)throw Error("Canvas unavailable");target.drawImage(buffer,0,0);buffer.width=0;buffer.height=0;
        if(prior!==page){const el=scrollRef.current;if(el){el.scrollTop=intent?.landing==="bottom"?el.scrollHeight:0;el.scrollLeft=0;}}
        if(active){completeCanvas.current=true;try{setRegions(scanEditorialCanvas(canvas))}catch{setRegions([])}
          void scanNativeMaterials(p,canvas).then(native=>{if(active)setRegions(old=>[...old,...native.filter(n=>!old.some(b=>n.x+n.w/2>=b.x&&n.x+n.w/2<=b.x+b.w&&n.y+n.h/2>=b.y&&n.y+n.h/2<=b.y+b.h))])}).catch(()=>{});
          if(lastAnimatedPage.current!==page){lastAnimatedPage.current=page;if(previous&&canvas.parentElement&&motionAllowed())turnCleanup.current=animatePageTurn(canvas.parentElement,previous,page>prior?1:-1);else if(intent?.source!=="wheel"&&motionAllowed())canvas.animate([{opacity:.84},{opacity:1}],{duration:160,easing:"ease-out"});}}
        if(pageIntent.current?.page===page)pageIntent.current=null;
      }catch(e){if(active){completeCanvas.current=false;const c=canvasRef.current;if(c){c.width=0;c.height=0;}setError(errorText(e));}}
      finally{if(active){pagePending.current=false;setRendering(false);}}
    })();
    return()=>{active=false;current?.cancel();turnCleanup.current?.();turnCleanup.current=null;};
  },[doc,page,zoom,fit,fit?available:0]);
  useEffect(()=>{
    function key(e:KeyboardEvent){if(e.key==="Control")setCtrlHeld(true);if(!doc||regionView)return;
      if(e.key==="Escape"){setTool("read");setPinMode(false);setRegionSelect(false);return;}
      if(regionSelect)return;
      if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="f"){e.preventDefault();setFocus(false);setPanel("search");requestAnimationFrame(()=>searchInput.current?.focus());return;}
      if(e.target instanceof HTMLInputElement||e.target instanceof HTMLTextAreaElement||e.target instanceof HTMLButtonElement||e.target instanceof HTMLSelectElement||(e.target instanceof HTMLElement&&e.target.isContentEditable))return;
      if((e.ctrlKey||e.metaKey)&&!e.altKey){
        if(e.key.toLowerCase()==="z"&&!closing){e.preventDefault();history(e.shiftKey);return;}
        if(e.key.toLowerCase()==="y"&&!closing){e.preventDefault();history(true);return;}
        if(e.key==="+"||e.key==="="||e.key==="-"){e.preventDefault();setFit(false);setZoom(Math.max(.5,Math.min(2.5,zoomActual.current+(e.key==="-"?-.25:.25))));return;}
        if(e.key==="0"){e.preventDefault();setFit(false);setZoom(1);return;}
      }
      if(e.ctrlKey||e.altKey||e.metaKey)return;
      if(e.key==="Home"){e.preventDefault();changePage(1);return;}
      if(e.key==="End"){e.preventDefault();changePage(doc.numPages);return;}
      if(e.key==="ArrowRight"||e.key==="PageDown"){e.preventDefault();changePage(page+1);}
      if(e.key==="ArrowLeft"||e.key==="PageUp"){e.preventDefault();changePage(page-1);}}
    const up=(e:KeyboardEvent)=>{if(e.key==="Control")setCtrlHeld(false)};const blur=()=>{setCtrlHeld(false);setPanning(false);pan.current=null;};window.addEventListener("keydown",key);window.addEventListener("keyup",up);window.addEventListener("blur",blur);return()=>{window.removeEventListener("keydown",key);window.removeEventListener("keyup",up);window.removeEventListener("blur",blur)};
  },[doc,page,closing,regionView,regionSelect]);
  return <section className="reader" data-reading-mode={readerMode}>
    <header className="reader-toolbar"><button className="icon-button" onClick={()=>void closeReader()} disabled={closing||saving||markupBusy} title="Kütüphaneye dön" aria-label="Kütüphaneye dön"><ArrowLeft/></button><div className="reader-title"><strong>{book.title}</strong><small>{book.book_id} · Çevrimiçi okuma</small></div><div className="reader-mode-switch" role="group" aria-label="Kitap görünümü" data-mode={readerMode}><span className="reader-mode-thumb" aria-hidden="true"/><button type="button" aria-pressed={readerMode==="pdf"} title="Klasik PDF görünümü" onClick={()=>switchReaderMode("pdf")}>PDF</button><button type="button" aria-pressed={readerMode==="live"} title="Etkileşimli kitap görünümü" onClick={()=>switchReaderMode("live")}>Canlı</button></div><span className="spacer"/><button className="icon-button" disabled={!doc||page<=1} onClick={()=>changePage(page-1)} aria-label="Önceki sayfa"><ChevronLeft/></button>
      <form className="reader-page" onSubmit={e=>{e.preventDefault();changePage(Number(draft));setDraft(String(Math.max(1,Math.min(doc?.numPages??1,Number(draft)||1))))}}><input aria-label="Sayfa numarası" inputMode="numeric" value={draft} disabled={!doc} onChange={e=>setDraft(e.target.value.replace(/\D/g,"").slice(0,6))}/><span>/ {doc?.numPages??"—"}</span></form>
      <button className="icon-button" disabled={!doc||page>=doc.numPages} onClick={()=>changePage(page+1)} aria-label="Sonraki sayfa"><ChevronRight/></button><span className="toolbar-separator"/><button className="icon-button" disabled={!doc||(!fit&&zoom<=.5)} onClick={()=>{setFit(false);setZoom(Math.max(.5,zoomActual.current-.25))}} aria-label="Uzaklaştır"><Minus/></button><span className="zoom-label">{fit?"Sığdır":Math.round(zoom*100)+"%"}</span><button className="icon-button" disabled={!doc||(!fit&&zoom>=2.5)} onClick={()=>{setFit(false);setZoom(Math.min(2.5,zoomActual.current+.25))}} aria-label="Yakınlaştır"><Plus/></button><button className="icon-button" aria-label="Genişliğe sığdır" title="Genişliğe sığdır" aria-pressed={fit} disabled={!doc} onClick={()=>setFit(v=>!v)}><Maximize size={18}/></button><button className="icon-button" title="Alan seç ve büyüt" aria-label="Alan seç ve büyüt" aria-pressed={regionSelect} disabled={!doc||rendering||closing} onClick={()=>{setTool("read");setPinMode(false);setRegionSelect(v=>!v)}}><ScanLine size={18}/></button><button className="icon-button" aria-label="Odak modu" title="Odak modu" aria-pressed={focus} onClick={()=>setFocus(v=>!v)}><Focus size={18}/></button><button className="icon-button" aria-label="Sayfaya not işareti koy" title="Sayfaya not işareti koy" aria-pressed={pinMode} disabled={!studyReady||saving||closing} onClick={()=>{setTool("read");setRegionSelect(false);setPinMode(v=>!v);setFocus(false);setPanel("notes")}}><MapPin size={18}/></button><button className="icon-button" title="Odak zamanlayıcısı" aria-label="Odak zamanlayıcısı" aria-pressed={showTimer} onClick={()=>setShowTimer(v=>!v)}><Timer size={18}/></button>{showTimer&&<FocusTimer compact model={timer}/>}<span className="toolbar-separator"/><button className="icon-button" title="Kitap materyalleri" aria-label="Kitap materyalleri" aria-pressed={!focus&&studyTab==="material"} onClick={()=>openStudy("material")}><BookOpen size={18}/></button><button className="icon-button" title="Deneyler" aria-label="Deneyler" aria-pressed={!focus&&studyTab==="lab"} onClick={()=>openStudy("lab")}><FlaskConical size={18}/></button><button className="icon-button" title="Sesli öğrenme" aria-label="Sesli öğrenme" aria-pressed={!focus&&studyTab==="audio"} onClick={()=>openStudy("audio")}><Headphones size={18}/></button><button className="icon-button" title="AI asistanı" aria-label="AI asistanı" aria-pressed={!focus&&studyTab==="assistant"} onClick={()=>openStudy("assistant")}><Sparkles size={18}/></button><div className="reader-progress" role="progressbar" aria-label="Okuma ilerlemesi" aria-valuemin={0} aria-valuemax={doc?.numPages??1} aria-valuenow={doc?page:0}><i style={{width:doc?page/doc.numPages*100+"%":"0%"}}/></div></header>
    <div className="reader-secondary-tools">{audioAsset&&audioAsset.bookId===book.book_id&&audioAsset.release===release&&<ReaderAudioTransport key={audioAsset.url} asset={audioAsset} rate={audioRate} setRate={setAudioRate}/>}
    <MarkupTools tool={tool} setTool={t=>{setTool(t);setPinMode(false);setRegionSelect(false)}} color={inkColor} setColor={setInkColor} width={inkWidth} setWidth={setInkWidth} undo={()=>history()} redo={()=>history(true)} clear={()=>updateMarks([])} save={()=>void saveMarks(page)} dirty={!!markState&&!sameMarks(markState.present,markState.saved)} busy={markupBusy} ready={!!markState&&studyReady&&!rendering&&!closing} canUndo={!!markState?.past.length} canRedo={!!markState?.future.length}/>
    </div>
    <div className={"reader-workspace"+(!focus&&studyTab?" with-dock":"")} style={{gridTemplateColumns:(focus?"minmax(0,1fr) 48px":panel?`${sideWidth}px 5px minmax(0,1fr) 48px`:"44px minmax(0,1fr) 48px")+(!focus&&studyTab?" minmax(260px, min(34vw, 380px))":"")}}>
    {!focus&&<aside className="reader-side">
      <nav aria-label="Okuyucu araçları" className={"reader-tools"+(panel?"":" vertical")}>
        <button className="icon-button" aria-label="İçindekiler" title="İçindekiler" aria-pressed={panel==="outline"} onClick={()=>setPanel(p=>p==="outline"?null:"outline")}><ListTree size={18}/></button>
        <button className="icon-button" aria-label="Sayfa önizlemeleri" title="Sayfa önizlemeleri" aria-pressed={panel==="thumbnails"} onClick={()=>setPanel(p=>p==="thumbnails"?null:"thumbnails")}><Images size={18}/></button>
        <button className="icon-button" aria-label="Kitapta ara" title="Kitapta ara (Ctrl+F)" aria-pressed={panel==="search"} onClick={()=>{setPanel("search");requestAnimationFrame(()=>searchInput.current?.focus())}}><Search size={18}/></button>
        <button className="icon-button" aria-label="Yer imleri" title="Yer imleri" aria-pressed={panel==="bookmarks"} onClick={()=>setPanel(p=>p==="bookmarks"?null:"bookmarks")}><Bookmark size={18}/></button>
        <button className="icon-button" aria-label="Notlar" title="Notlar" aria-pressed={panel==="notes"} onClick={()=>setPanel(p=>p==="notes"?null:"notes")}><NotebookPen size={18}/></button>
        {panel&&<button className="icon-button" aria-label="Paneli kapat" title="Paneli kapat" onClick={()=>setPanel(null)}><PanelLeftClose size={18}/></button>}
      </nav>
      {panel&&<div className="reader-panel" key={panel}>
      {panel==="outline"&&<><h3 style={{fontSize:14}}>İçindekiler</h3>{outlineBusy&&<p className="small">Bölümler okunuyor…</p>}{outlineError&&<div role="alert" className="error">{outlineError}</div>}{doc&&!outlineBusy&&!outline.length&&<p className="small">Bu PDF'de gömülü içindekiler bulunamadı.</p>}{outline.map((item,i)=><button className="nav" key={i} disabled={!item.dest} onClick={()=>void goToOutline(item)} style={{whiteSpace:"normal",overflowWrap:"anywhere",fontSize:12,paddingLeft:8+Math.min(item.depth,6)*12}}>{item.title}</button>)}</>}
      {panel==="thumbnails"&&doc&&<ReaderThumbnails doc={doc} page={page} bookmarks={bookmarks} notes={notes.map(n=>n.page)} go={changePage}/>}
      {panel==="search"&&<><h3 style={{fontSize:14}}>Kitapta ara</h3><form onSubmit={runSearch} style={{display:"grid",gap:6}}><input ref={searchInput} aria-label="Aranacak metin" placeholder="Kelime veya ifade" value={search} maxLength={120} onChange={e=>{stopSearch();setSearch(e.target.value);setHits([]);setScanned(0);setSearchError("")}} style={{width:"100%",minWidth:0,padding:9,border:"1px solid var(--line)",borderRadius:6,background:"var(--bg)",color:"var(--text)"}}/><button className="primary" disabled={!doc||searching} type="submit">Ara</button></form>{searching&&<button className="secondary" onClick={stopSearch}>Aramayı durdur</button>}{doc&&scanned>0&&<p className="small" role="status">{scanned}/{doc.numPages} sayfa · {hits.length} eşleşen sayfa</p>}{searchError&&<p className="small" role="status">{searchError}</p>}{doc&&!searching&&scanned===doc.numPages&&!hits.length&&<p className="small">Eşleşme bulunamadı.</p>}{hits.map(h=><button className="nav" key={h.page} onClick={()=>changePage(h.page)} style={{display:"grid",whiteSpace:"normal",gap:4,textAlign:"left",fontSize:12,overflowWrap:"anywhere"}}><strong>Sayfa {h.page}</strong><span className="muted">{h.excerpt}</span></button>)}</>}
      {panel==="bookmarks"&&<><h3 style={{fontSize:14}}>Yer imleri</h3><p className="small">Bu hesap ve kitap sürümü için cihazda saklanır.</p><button className="primary" disabled={!doc||!studyReady||saving||closing} onClick={()=>void toggleBookmark()}><BookmarkPlus size={16}/>{bookmarks.includes(page)?"Bu sayfayı kaldır":"Bu sayfayı işaretle"}</button>{bookmarks.map(n=><button key={n} className="nav" onClick={()=>changePage(n)}><Bookmark size={16}/> Sayfa {n}</button>)}</>}
      {panel==="notes"&&<><h3 style={{fontSize:14}}>Kişisel notlar</h3><p className="small">Sayfa {page} · Bu cihazda saklanır.</p><button className="compact-button" disabled={!studyReady||saving||closing} onClick={()=>{setTool("read");setRegionSelect(false);setPinMode(v=>!v)}}><MapPin size={15}/>{pinMode?"Konum seçimini iptal et":pin?"İşareti taşı":"Sayfaya işaret koy"}</button>{pinMode&&<p className="small">PDF üzerinde istediğin noktaya tıkla, ardından notu kaydet.</p>}{anchors[page]&&<button className="compact-button" disabled={closing||saving} onClick={()=>setAnchors(old=>{const next={...old};delete next[page];return next})}>Yeni konum işaretini iptal et</button>}<textarea aria-label="Sayfa notu" value={noteText} maxLength={4000} disabled={!doc||!studyReady||saving||closing} onChange={e=>setDrafts(old=>({...old,[page]:e.target.value}))} style={{width:"100%",minHeight:130,resize:"vertical",padding:10,border:"1px solid var(--line)",borderRadius:8,background:"var(--bg)",color:"var(--text)",font:"inherit",fontSize:13}}/><button className="primary" disabled={!studyReady||saving||closing} onClick={()=>void saveNote()}>{saving?"Kaydediliyor…":"Notu kaydet"}</button><button className="compact-button" disabled={!studyReady||saving||closing||(!savedNote&&!noteText)} onClick={()=>void deleteNote(page)}><Trash2 size={15}/>Notu sil</button><h3>Kitaptaki notlar ({notes.length})</h3>{notes.length===0&&<p className="small">Henüz kayıtlı not yok.</p>}{[...notes].sort((a,b)=>a.page-b.page).map(n=><div className={"reader-note-row"+(n.page===page?" selected":"")} key={n.page}><button className="nav" onClick={()=>changePage(n.page)}><strong>Sayfa {n.page}</strong><span className="muted">{n.text.slice(0,120)}</span></button><button className="icon-button" disabled={saving||closing} title={"Sayfa "+n.page+" notunu sil"} aria-label={"Sayfa "+n.page+" notunu sil"} onClick={()=>void deleteNote(n.page)}><Trash2 size={15}/></button></div>)}</>}
      {studyError&&<div className="error" role="alert">{studyError}</div>}
      </div>}
    </aside>}{!focus&&panel&&<div role="separator" aria-label="Yan panel genişliği" aria-orientation="vertical" aria-valuemin={220} aria-valuemax={460} aria-valuenow={sideWidth} tabIndex={0} className="reader-resizer" onKeyDown={e=>{if(e.key==="ArrowLeft"||e.key==="ArrowRight"){e.preventDefault();e.stopPropagation();setSideWidth(w=>Math.max(220,Math.min(460,w+(e.key==="ArrowRight"?20:-20))))}}} onPointerDown={e=>{e.currentTarget.setPointerCapture(e.pointerId)}} onPointerMove={e=>{if(e.currentTarget.hasPointerCapture(e.pointerId))setSideWidth(Math.max(220,Math.min(460,e.clientX)))}}/>}
    <div className={"reader-scroll"+(panning?" panning":ctrlHeld?" pan-ready":"")} ref={scrollRef} aria-busy={loading||rendering}
      onPointerDownCapture={e=>{if(!e.ctrlKey||e.button!==0||!(e.target instanceof Element)||!e.target.closest(".page-frame")||e.target.closest("textarea,input,button,[contenteditable]"))return;e.preventDefault();e.stopPropagation();const el=e.currentTarget;pan.current={id:e.pointerId,x:e.clientX,y:e.clientY,left:el.scrollLeft,top:el.scrollTop};panClick.current=true;el.setPointerCapture(e.pointerId);setPanning(true)}}
      onPointerMove={e=>{const p=pan.current;if(!p||p.id!==e.pointerId)return;e.preventDefault();e.currentTarget.scrollLeft=p.left+p.x-e.clientX;e.currentTarget.scrollTop=p.top+p.y-e.clientY;}}
      onPointerUp={e=>{if(pan.current?.id===e.pointerId){pan.current=null;setPanning(false);if(e.currentTarget.hasPointerCapture(e.pointerId))e.currentTarget.releasePointerCapture(e.pointerId);window.setTimeout(()=>{panClick.current=false},0)}}}
      onPointerCancel={()=>{pan.current=null;panClick.current=false;setPanning(false)}} onLostPointerCapture={()=>{pan.current=null;setPanning(false)}} onClickCapture={e=>{if(panClick.current||e.ctrlKey){e.stopPropagation();e.preventDefault();panClick.current=false}}}>{confirmClose&&<div className="notice" role="alert">Kaydedilmemiş notların veya çizimlerin var. <button className="primary" onClick={()=>void saveAllAndClose()} disabled={!studyReady||closing||saving||markupBusy}><Save size={16}/>{closing?"Kaydediliyor…":"Tümünü kaydet ve dön"}</button><button className="secondary" onClick={()=>void closeReader(true)} disabled={closing||saving}>Kaydetmeden dön</button><button className="secondary" disabled={closing} onClick={()=>setConfirmClose(false)}>Okumaya devam et</button></div>}{!studyReady&&doc&&studyError&&<div className="error" role="alert">Çalışma alanı kullanılamıyor: {studyError}</div>}{studyReady&&studyError&&<div className="error" role="alert">{studyError} <button className="secondary" onClick={()=>void closeReader(true)}>Kaydetmeden dön</button></div>}
      {markupError&&<div className="error" role="alert">{markupError} {markState&&<button className="compact-button" onClick={()=>{setMarkupError("");void saveMarks(page)}}>Tekrar kaydet</button>}</div>}{loading&&<div className="empty"><BookOpen size={34}/><h3>Kitap doğrulanıyor…</h3><p>Güvenli bağlantı üzerinden hazırlanıyor.</p></div>}
      {error&&<div role="alert" className="error">{error}</div>}{readerMode==="live"&&nativeFailed.includes(nativeKey)&&<p className="native-fallback-note" role="status">Kaynak görünümü hazırlanamadı; özgün PDF gösteriliyor.</p>}
      {doc&&nativeVisible&&matchedLiving&&nativeContent&&<NativeReadingPage key={nativeKey} pack={matchedLiving} content={nativeContent} materials={materials} open={region=>{if(!rendering&&completeCanvas.current)setRegionView(region)}} original={()=>switchReaderMode("pdf")} fail={failNative} scale={fit?1:zoom}/>}
      {doc&&<div className={"page-frame"+(pinMode?" pin-mode":"")+(nativeVisible?" native-pdf-buffer":"")} aria-hidden={nativeVisible||undefined} onClick={e=>{if(!pinMode||rendering||saving||closing)return;const rect=e.currentTarget.getBoundingClientRect();if(rect.width<=0||rect.height<=0)return;setAnchors(old=>({...old,[page]:{x:Math.max(0,Math.min(1,(e.clientX-rect.left)/rect.width)),y:Math.max(0,Math.min(1,(e.clientY-rect.top)/rect.height))}}));setPinMode(false);setFocus(false);setPanel("notes")}}><canvas ref={canvasRef} aria-label={`PDF sayfa ${page}`} className="pdf-page"/>{markState&&!rendering&&<MarkupLayer key={page} marks={markState.present} tool={tool} color={inkColor} width={inkWidth} disabled={!studyReady||closing||pinMode||regionSelect} change={updateMarks}/>}{readerMode==="live"&&!regionSelect&&!rendering&&!closing&&tool==="read"&&!pinMode&&!ctrlHeld&&<RegionHotspots regions={materials} open={setRegionView}/>}{regionSelect&&!rendering&&!pinMode&&<RegionSelection select={b=>{setRegionSelect(false);setRegionView(b)}} cancel={()=>setRegionSelect(false)}/>}{pin&&!rendering&&<button className="page-note-pin" style={{left:pin.x*100+"%",top:pin.y*100+"%"}} title="Sayfa notunu aç" aria-label="Sayfa notunu aç" onClick={e=>{e.stopPropagation();setFocus(false);setPanel("notes")}}><NotebookPen size={15}/></button>}</div>}
    </div><aside className="page-jump-rail" aria-label="Hızlı sayfa geçişi"><button className="icon-button" title="İlk sayfa" aria-label="İlk sayfa" disabled={!doc||page===1} onClick={()=>changePage(1)}>⇡</button><strong>{jump??page}</strong><input type="range" min={1} max={doc?.numPages??1} value={jump??page} disabled={!doc} aria-label="Sayfa geçiş çubuğu" onChange={e=>setJump(Number(e.target.value))} onPointerUp={e=>{changePage(Number(e.currentTarget.value));setJump(null)}} onKeyUp={e=>{changePage(Number(e.currentTarget.value));setJump(null)}} onBlur={()=>{if(jump!==null)changePage(jump);setJump(null)}}/><small>{doc?.numPages??"—"}</small><button className="icon-button" title="Son sayfa" aria-label="Son sayfa" disabled={!doc||page===doc.numPages} onClick={()=>changePage(doc!.numPages)}>⇣</button></aside>{!focus&&studyTab&&<StudyDock tab={studyTab} change={setStudyTab} close={()=>setStudyTab(null)} context={{book,page,release,materials:readerMode==="live"?materials:regions,openMaterial:setRegionView,audioRate,setAudioRate}}/>}</div><footer className="status"><span>{rendering?"Sayfa hazırlanıyor…":markupBusy?"İşaretler kaydediliyor…":dirty?"Kaydedilmemiş çalışma var":studyReady?"Yerel çalışma alanı · Staging":"Bellek içi okuyucu · Staging"}</span><span>{readerMode==="live"?(nativeVisible?"Canlı · Kaynak · ":"Canlı · PDF uyumluluk · "):"PDF · "}{doc? page+" / "+doc.numPages:""}</span></footer>
  {doc&&regionView&&<RegionViewer doc={doc} page={page} region={regionView} source={canvasRef.current} close={()=>setRegionView(null)}/>}
  </section>
}

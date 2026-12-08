import {useEffect,useRef,useState} from "react";
import {invoke} from "@tauri-apps/api/core";
import {BookOpen,NotebookPen,Plus,Search,Save,Trash2,Sigma,RefreshCw} from "lucide-react";
import katex from "katex";
import "katex/dist/katex.min.css";

type Entry={id:number;title:string;body:string;formula:string;updated_ms:number};
type Draft={id:number|null;title:string;body:string;formula:string};
type PageNote={book_id:string;release:string;page:number;text:string};
const empty=():Draft=>({id:null,title:"",body:"",formula:""});
const samples=[{label:"Kesir",tex:"\\frac{a}{b}"},{label:"İntegral",tex:"\\int_a^b f(x)\\,dx"},{label:"Türev",tex:"\\frac{dy}{dt}"},{label:"Matris",tex:"\\begin{bmatrix}a&b\\\\c&d\\end{bmatrix}"},{label:"Durum uzayı",tex:"\\dot{x}=Ax+Bu"}];
function Equation({formula}:{formula:string}){
  const ref=useRef<HTMLDivElement>(null),[error,setError]=useState("");
  useEffect(()=>{
    const el=ref.current;if(!el)return;
    el.replaceChildren();setError("");
    if(!formula.trim())return;
    const t=window.setTimeout(()=>{
      try{katex.render(formula,el,{displayMode:true,throwOnError:true,trust:false,strict:"error",maxExpand:500,maxSize:10});}
      catch{el.replaceChildren();setError("Formül tamamlanmamış veya desteklenmeyen komut içeriyor.")}
    },180);
    return()=>window.clearTimeout(t);
  },[formula]);
  return <div className="equation-preview"><div ref={ref}/>{!formula.trim()&&<p>Formül önizlemesi</p>}{error&&<p role="status">{error}</p>}</div>
}
export default function Notebook({onExpired,onDirty}:{onExpired:()=>void;onDirty:(dirty:boolean)=>void}){
  const [entries,setEntries]=useState<Entry[]>([]),[pageNotes,setPageNotes]=useState<PageNote[]>([]),[tab,setTab]=useState<"own"|"pages">("own"),[query,setQuery]=useState("");
  const [draft,setDraft]=useState<Draft>(empty),[baseline,setBaseline]=useState<Draft>(empty),[busy,setBusy]=useState(true),[error,setError]=useState(""),[notice,setNotice]=useState("");
  const alive=useRef(true),formulaRef=useRef<HTMLTextAreaElement>(null);
  const dirty=JSON.stringify(draft)!==JSON.stringify(baseline);
  useEffect(()=>{onDirty(dirty);return()=>onDirty(false)},[dirty,onDirty]);
  const failure=(e:unknown)=>{if(!alive.current)return;const s=typeof e==="string"?e:"Not defteri işlemi tamamlanamadı.";setError(s);if(s.startsWith("Oturum sona erdi"))onExpired()};
  async function load(){setBusy(true);setError("");try{const [items,pages]=await Promise.all([invoke<Entry[]>("load_notebook"),invoke<PageNote[]>("load_page_notes")]);if(alive.current){setEntries(items);setPageNotes(pages)}}catch(e){failure(e)}finally{if(alive.current)setBusy(false)}}
  useEffect(()=>{alive.current=true;void load();return()=>{alive.current=false}},[]);
  function select(d:Draft){if(dirty&&!window.confirm("Kaydedilmemiş değişiklikler silinsin mi?"))return;setDraft(d);setBaseline(d);setNotice("");setError("");setTab("own")}
  async function save(){
    if(busy||!draft.title.trim())return;setBusy(true);setError("");setNotice("");
    try{const id=await invoke<number>("save_notebook",{...draft,title:draft.title.trim()});const next={...draft,id,title:draft.title.trim()};if(!alive.current)return;setDraft(next);setBaseline(next);setNotice("Not kaydedildi.");const items=await invoke<Entry[]>("load_notebook");if(alive.current)setEntries(items)}
    catch(e){failure(e)}finally{if(alive.current)setBusy(false)}
  }
  async function remove(){
    if(busy||draft.id===null||!window.confirm("Bu not kalıcı olarak silinsin mi?"))return;setBusy(true);setError("");
    try{await invoke("delete_notebook",{id:draft.id});if(alive.current){setEntries(old=>old.filter(n=>n.id!==draft.id));setDraft(empty());setBaseline(empty());setNotice("Not silindi.")}}
    catch(e){failure(e)}finally{if(alive.current)setBusy(false)}
  }
  function insert(tex:string){const el=formulaRef.current;const start=el?.selectionStart??draft.formula.length,end=el?.selectionEnd??start;const next=draft.formula.slice(0,start)+tex+draft.formula.slice(end);if(next.length<=2000){setDraft(d=>({...d,formula:next}));requestAnimationFrame(()=>{el?.focus();el?.setSelectionRange(start+tex.length,start+tex.length)})}}
  useEffect(()=>{const key=(e:KeyboardEvent)=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="s"){e.preventDefault();void save()}};window.addEventListener("keydown",key);return()=>window.removeEventListener("keydown",key)},[draft,busy]);
  const norm=(s:string)=>s.toLocaleLowerCase("tr");
  return <><div className="page-head"><div><div className="eyebrow">SCHOLAR NOTEBOOK</div><h1>Not defteri</h1><p>Kendi ders notların, denklemlerin ve kitap notların.</p></div><button className="compact-button" disabled={busy} onClick={()=>select(empty())}><Plus size={17}/> Yeni not</button></div>
  <div className="notebook-grid"><aside className="settings-section notebook-list"><div className="notebook-tabs"><button className="compact-button" aria-pressed={tab==="own"} onClick={()=>setTab("own")}><NotebookPen size={15}/> Notlar</button><button className="compact-button" aria-pressed={tab==="pages"} onClick={()=>setTab("pages")}><BookOpen size={15}/> Kitap</button><button className="icon-button" title="Yenile" aria-label="Notları yenile" disabled={busy} onClick={()=>void load()}><RefreshCw size={16}/></button></div><label className="notebook-search"><Search size={16}/><input aria-label="Notlarda ara" value={query} onChange={e=>setQuery(e.target.value)} placeholder="Notlarda ara"/></label>
  {tab==="own"?entries.filter(n=>norm(n.title+" "+n.body+" "+n.formula).includes(norm(query))).map(n=><button className={"notebook-item"+(draft.id===n.id?" chosen":"")} key={n.id} disabled={busy} onClick={()=>select({id:n.id,title:n.title,body:n.body,formula:n.formula})}><strong>{n.title}</strong><small>{n.body.slice(0,90)||"Formül notu"}</small></button>):pageNotes.filter(n=>norm(n.book_id+" "+n.page+" "+n.text).includes(norm(query))).map(n=><article className="page-note-summary" key={n.book_id+n.release+n.page}><strong>{n.book_id} · Sayfa {n.page}</strong><small>Sürüm {n.release.slice(0,8)}</small><p>{n.text}</p><button className="compact-button" disabled={busy} onClick={()=>select({id:null,title:n.book_id+" · Sayfa "+n.page,body:n.text,formula:""})}>Not defterine kopyala</button></article>)}
  {!busy&&!(tab==="own"?entries.length:pageNotes.length)&&<p className="small">Henüz kayıt yok.</p>}</aside>
  <section className="settings-section notebook-editor"><div className="notebook-editor-head"><span className="small muted">{dirty?"Kaydedilmemiş değişiklik":draft.id?"Kaydedilmiş not":"Yeni not"}</span><button className="compact-button" disabled={busy||draft.id===null} onClick={()=>void remove()}><Trash2 size={15}/> Sil</button><button className="compact-button" disabled={busy||!draft.title.trim()} onClick={()=>void save()}><Save size={15}/> Kaydet</button></div>
  <input className="notebook-title" aria-label="Not başlığı" placeholder="Not başlığı" maxLength={160} disabled={busy} value={draft.title} onChange={e=>setDraft(d=>({...d,title:e.target.value}))}/>
  <textarea className="notebook-body" aria-label="Ders notu" placeholder="Ders notlarını buraya yaz…" maxLength={24000} disabled={busy} value={draft.body} onChange={e=>setDraft(d=>({...d,body:e.target.value}))}/>
  <h2><Sigma size={19}/> Matematik</h2><div className="formula-tools">{samples.map(s=><button key={s.label} className="compact-button" disabled={busy} onClick={()=>insert(s.tex)}>{s.label}</button>)}</div>
  <textarea ref={formulaRef} className="formula-input" aria-label="LaTeX formülü" placeholder="LaTeX ifadesi" maxLength={2000} disabled={busy} value={draft.formula} onChange={e=>setDraft(d=>({...d,formula:e.target.value}))}/><Equation formula={draft.formula}/>
  {error&&<div className="error" role="alert">{error}</div>}{notice&&<div className="notice" role="status">{notice}</div>}<p className="small">Ctrl+S ile kaydet. Notlar yerel ve hesap bazlıdır; bulut senkronizasyonu yok.</p></section></div></>
}

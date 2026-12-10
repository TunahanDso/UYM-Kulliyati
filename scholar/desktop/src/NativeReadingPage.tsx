import {useEffect,useRef,useState} from "react";
import {invoke} from "@tauri-apps/api/core";
import katex from "katex";
import "katex/dist/katex.min.css";
import {BookOpen,ExternalLink} from "lucide-react";
import type {LivingPackage,LivingElement,ReadingPage} from "./livingPackage";
import type {BoxRegion} from "./readerRegions";

function NativeFormula({element,fail}:{element:LivingElement;fail:()=>void}){
 const ref=useRef<HTMLDivElement>(null);
 useEffect(()=>{const el=ref.current;if(!el)return;try{
  if(!element.latex)throw Error("Missing formula");
  katex.render(element.latex,el,{displayMode:true,throwOnError:true,trust:false,strict:"error",maxExpand:500,maxSize:12});
 }catch{fail()}return()=>el.replaceChildren()},[element]);
 return <div className="native-formula" ref={ref}/>;
}
function NativeVisual({pack,element,fail}:{pack:LivingPackage;element:LivingElement;fail:()=>void}){
 const [url,setUrl]=useState("");
 useEffect(()=>{
  let active=true,objectUrl="";setUrl("");
  const a=pack.assets.find(x=>x.sha256===element.asset_sha256);
  if(!a||!["image/png","image/jpeg","image/webp"].includes(a.media_type)){fail();return}
  void invoke<ArrayBuffer>("read_living_asset",{bookId:pack.book_id,release:pack.pdf_sha256,sha:a.sha256}).then(data=>{
   if(!active)return;
   if(data.byteLength!==a.bytes){fail();return}
   objectUrl=URL.createObjectURL(new Blob([data],{type:a.media_type}));setUrl(objectUrl);
  }).catch(()=>{if(active)fail()});
  return()=>{active=false;if(objectUrl)URL.revokeObjectURL(objectUrl)}
 },[pack,element]);
 return url?<img src={url} alt={element.description||element.title} onError={fail}/>:<div className="native-asset-loading" role="status">Şekil yükleniyor…</div>;
}
export function NativeReadingPage({pack,content,materials,open,original,fail,scale}:{pack:LivingPackage;content:ReadingPage;materials:BoxRegion[];open:(r:BoxRegion)=>void;original:()=>void;fail:()=>void;scale:number}){
 const byId=new Map(pack.elements.map(x=>[x.id,x]));
 return <article className="native-reading-page" style={{fontSize:Math.max(13,Math.min(27,17*scale))}} aria-label={"Kaynak tabanlı sayfa "+content.page}>
  <header className="native-reading-head"><span><BookOpen size={15}/> Kaynak tabanlı okuma · {content.page}</span><button className="compact-button" onClick={original}><ExternalLink size={14}/> Özgün sayfa</button></header>
  <div className="native-reading-body">{content.blocks.map((b,i)=>{
   if(b.kind==="heading")return <h2 key={i}>{b.text}</h2>;
   if(b.kind==="paragraph")return <p key={i}>{b.text}</p>;
   if(b.kind==="code")return <pre key={i}><code>{b.text}</code></pre>;
   if(b.kind!=="material")return null;
   const e=byId.get(b.element_id),region=materials.find(x=>x.element?.id===b.element_id);
   if(!e||!region)return <button key={i} onClick={original}>Bu içerik kullanılamıyor · Özgün sayfayı göster</button>;
   return <figure key={e.id} className={"native-material native-material-"+e.kind}><button className="native-material-content" onClick={()=>open(region)} aria-label={e.title+" ayrıntısını aç"}>{e.kind==="formula"?<NativeFormula element={e} fail={fail}/>:<NativeVisual pack={pack} element={e} fail={fail}/>}</button><figcaption><strong>{e.title}</strong>{e.description&&<span>{e.description}</span>}</figcaption></figure>
  })}</div>
  <footer>UYM · Özgün yayın sayfası {content.page}</footer>
 </article>
}

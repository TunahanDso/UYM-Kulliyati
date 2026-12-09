import {useEffect,useRef,useState} from "react";
import {invoke} from "@tauri-apps/api/core";
import katex from "katex";
import "katex/dist/katex.min.css";
import {Maximize2,ScanLine,X} from "lucide-react";
import type {PDFDocumentProxy,RenderTask} from "pdfjs-dist";
import {motionAllowed,type BoxRegion} from "./readerRegions";
export function RegionHotspots({regions,open}:{regions:BoxRegion[];open:(region:BoxRegion)=>void}){
 return <div className="reader-region-layer">{regions.map((b,i)=><button key={i} type="button" className="reader-region-hotspot" style={{left:b.x*100+"%",top:b.y*100+"%",width:b.w*100+"%",height:b.h*100+"%"}} title={b.label??"İçerik kutusunu büyüt"} aria-label={b.label??("İçerik kutusunu büyüt "+(i+1))} onClick={e=>{e.stopPropagation();if(!e.ctrlKey&&!e.metaKey)open(b)}}><span><Maximize2 size={13}/> Büyüt</span></button>)}</div>
}
export function RegionSelection({select,cancel}:{select:(region:BoxRegion)=>void;cancel:()=>void}){
 const start=useRef<{x:number;y:number;id:number}|null>(null),[rect,setRect]=useState<BoxRegion|null>(null);
 const position=(e:React.PointerEvent<HTMLDivElement>)=>{const b=e.currentTarget.getBoundingClientRect();return {x:Math.max(0,Math.min(1,(e.clientX-b.left)/b.width)),y:Math.max(0,Math.min(1,(e.clientY-b.top)/b.height))}};
 const range=(a:{x:number;y:number},b:{x:number;y:number})=>({x:Math.min(a.x,b.x),y:Math.min(a.y,b.y),w:Math.abs(a.x-b.x),h:Math.abs(a.y-b.y)});
 return <div className="reader-select-region" role="group" aria-label="Büyütülecek alanı sürükleyerek seç" onPointerDown={e=>{if(e.button!==0||e.ctrlKey||e.metaKey)return;e.stopPropagation();const p=position(e);start.current={...p,id:e.pointerId};e.currentTarget.setPointerCapture(e.pointerId);setRect({x:p.x,y:p.y,w:0,h:0})}} onPointerMove={e=>{if(start.current?.id===e.pointerId)setRect(range(start.current,position(e)))}} onPointerUp={e=>{const a=start.current;if(!a||a.id!==e.pointerId)return;const b=range(a,position(e));start.current=null;setRect(null);if(b.w>=.025&&b.h>=.015)select(b)}} onPointerCancel={()=>{start.current=null;setRect(null)}}><div className="reader-select-hint"><ScanLine size={15}/> Bir alan seç <button type="button" onPointerDown={e=>e.stopPropagation()} onClick={e=>{e.stopPropagation();cancel()}} aria-label="Alan seçimini iptal et"><X size={16}/></button></div>{rect&&<div className="reader-select-rect" style={{left:rect.x*100+"%",top:rect.y*100+"%",width:rect.w*100+"%",height:rect.h*100+"%"}}/>}</div>
}
export function RegionViewer({doc,page,region,source,close}:{doc:PDFDocumentProxy;page:number;region:BoxRegion;source:HTMLCanvasElement|null;close:()=>void}){
 const dialog=useRef<HTMLDialogElement>(null),canvas=useRef<HTMLCanvasElement>(null),math=useRef<HTMLDivElement>(null),[error,setError]=useState(false),[closing,setClosing]=useState(false),[nativeReady,setNativeReady]=useState(false),[imageUrl,setImageUrl]=useState("");
 useEffect(()=>{const d=dialog.current;if(!d)return;d.showModal();if(motionAllowed()){d.animate([{opacity:0,transform:"translateY(12px) scale(.965)"},{opacity:1,transform:"translateY(0) scale(1)"}],{duration:260,easing:"cubic-bezier(.18,.78,.23,1)",fill:"both"})}return()=>{if(d.open)d.close()}},[]);
 function dismiss(){if(closing)return;const d=dialog.current;if(!d||!motionAllowed()){close();return}setClosing(true);const a=d.animate([{opacity:1,transform:"translateY(0) scale(1)"},{opacity:0,transform:"translateY(7px) scale(.98)"}],{duration:140,easing:"ease-in",fill:"forwards"});a.onfinish=close;a.oncancel=close}
 useEffect(()=>{
  let active=true,objectUrl="";setNativeReady(false);setImageUrl("");
  if(region.element?.kind==="formula"&&region.element.latex&&math.current){
   try{katex.render(region.element.latex,math.current,{displayMode:true,throwOnError:true,trust:false,strict:"error",maxExpand:500,maxSize:12});setNativeReady(true)}catch{math.current.replaceChildren()}
  }else if(region.asset&&region.bookId&&region.release&&["image/png","image/jpeg","image/webp"].includes(region.asset.media_type)){
   const asset=region.asset;
   void invoke<ArrayBuffer>("read_living_asset",{bookId:region.bookId,release:region.release,sha:asset.sha256}).then(bytes=>{
    if(!active||bytes.byteLength!==asset.bytes)return;
    objectUrl=URL.createObjectURL(new Blob([bytes],{type:asset.media_type}));setImageUrl(objectUrl);
   }).catch(()=>{});
  }
  return()=>{active=false;if(objectUrl)URL.revokeObjectURL(objectUrl)};
 },[region]);
 useEffect(()=>{const c=canvas.current;if(!c||nativeReady)return;let active=true,task:RenderTask|undefined;setError(false);
 if(source&&source.width&&source.height){c.width=Math.max(1,Math.round(source.width*region.w));c.height=Math.max(1,Math.round(source.height*region.h));const ctx=c.getContext("2d",{alpha:false});ctx?.drawImage(source,source.width*region.x,source.height*region.y,source.width*region.w,source.height*region.h,0,0,c.width,c.height)}
 void(async()=>{try{const p=await doc.getPage(page);if(!active)return;const base=p.getViewport({scale:1}),bw=base.width*region.w,bh=base.height*region.h,scale=Math.min(5,1600/bw,Math.sqrt(6000000/(bw*bh)));const vp=p.getViewport({scale});
 const temp=document.createElement("canvas");temp.width=Math.max(1,Math.ceil(vp.width*region.w));temp.height=Math.max(1,Math.ceil(vp.height*region.h));const ctx=temp.getContext("2d",{alpha:false});if(!ctx)throw Error("Canvas unavailable");
 task=p.render({canvas:temp,canvasContext:ctx,viewport:vp,transform:[1,0,0,1,-vp.width*region.x,-vp.height*region.y]});await task.promise;if(!active)return;c.width=temp.width;c.height=temp.height;c.getContext("2d",{alpha:false})?.drawImage(temp,0,0);
 }catch{if(active)setError(true)}})();return()=>{active=false;task?.cancel()};
 },[doc,page,region,source,nativeReady]);
 return <dialog className={"reader-region-dialog reader-region-"+(region.kind??"box")} ref={dialog} aria-label={region.label??"Kitap içeriği"} onCancel={e=>{e.preventDefault();dismiss()}} onClick={e=>{if(e.target===e.currentTarget)dismiss()}}><section className="reader-region-window"><header><div><strong>{region.label??"Kitap içeriği"}</strong><small>Sayfa {page}{region.description?" · "+region.description:""} · {nativeReady?"Özgün LaTeX / kaynak varlığı":"Özgün PDF"}</small></div><button autoFocus className="icon-button" title="Kapat" aria-label="Büyütülmüş içeriği kapat" onClick={dismiss}><X size={20}/></button></header><div className="reader-region-scroll"><div ref={math} className="reader-source-formula" hidden={!nativeReady||region.kind!=="formula"}/>{imageUrl&&<img className="reader-source-image" src={imageUrl} alt={region.description||region.label||"Kitap şekli"} onLoad={()=>setNativeReady(true)} onError={()=>{setImageUrl("");setNativeReady(false)}}/>}<canvas ref={canvas} hidden={nativeReady} aria-label={region.label??"Büyütülmüş PDF alanı"}/></div>{error&&!nativeReady&&<p className="small">Yüksek çözünürlük hazırlanamadı; mevcut sayfa görüntüsü gösteriliyor.</p>}{nativeReady&&region.element?.source&&<p className="reader-material-provenance">Kaynak: {region.element.source.file} · {region.element.source.start}–{region.element.source.end}</p>}</section></dialog>
}

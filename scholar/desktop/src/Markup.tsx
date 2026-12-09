import {useEffect,useRef,useState} from "react";
import type {PointerEvent as PE} from "react";
import {MousePointer2,Pen,Highlighter,Type,Eraser,Undo2,Redo2,Save,Trash2} from "lucide-react";
import {type Mark,type Point,type Rect,type Ink,type TextBox,rect,inside,bounds,groupBounds,hit,intersects,moveGroup,textRect,clamp} from "./markupGeometry";
export type {Mark,Point} from "./markupGeometry";
export type Tool="read"|"pen"|"highlight"|"text"|"erase";
export const colors=["#172033","#2463eb","#c52b38","#16834b","#e6aa00"];
type Props={marks:Mark[];tool:Tool;color:string;width:number;disabled:boolean;change:(m:Mark[])=>void};
type Gesture={id:number;start:Point;current:Point;kind:"select"|"box"|"move"|"resize"|"ink";ink?:Ink;indices?:number[]};
type Edit={index:number|null;mark:TextBox};
function drawMark(m:Mark,i:number){
 if(m.kind==="textbox")return <foreignObject key={i} x={m.box.x*1000} y={m.box.y*1000} width={m.box.w*1000} height={m.box.h*1000} pointerEvents="none"><div style={{fontSize:m.size,color:m.color,lineHeight:1.2,whiteSpace:"pre-wrap",overflowWrap:"anywhere",overflow:"hidden",height:"100%",boxSizing:"border-box"}}>{m.text}</div></foreignObject>;
 if(m.kind==="text")return <text key={i} x={m.at.x*1000} y={m.at.y*1000} fontSize={m.size} fill={m.color} dominantBaseline="hanging">{m.text}</text>;
 return <polyline key={i} points={(m.points.length===1?[m.points[0],{x:m.points[0].x+.0001,y:m.points[0].y}]:m.points).map(p=>p.x*1000+","+p.y*1000).join(" ")} fill="none" stroke={m.color} strokeWidth={m.width} strokeOpacity={m.highlight?.3:1} strokeLinecap="round" strokeLinejoin="round"/>;
}
function outline(r:Rect,dash=true){return <rect x={r.x*1000} y={r.y*1000} width={r.w*1000} height={r.h*1000} fill="#2463eb" fillOpacity={.08} stroke="#2463eb" strokeWidth={1.5} strokeDasharray={dash?"6 4":undefined} vectorEffect="non-scaling-stroke" pointerEvents="none"/>}
export function MarkupLayer({marks,tool,color,width,disabled,change}:Props){
 const active=useRef<Gesture|null>(null),emitted=useRef<Mark[]|null>(null),svg=useRef<SVGSVGElement>(null),input=useRef<HTMLTextAreaElement>(null),menuRef=useRef<HTMLDivElement>(null);
 const [gesture,setGesture]=useState<Gesture|null>(null),[selected,setSelected]=useState<number[]>([]),[menu,setMenu]=useState<Point|null>(null),[edit,setEdit]=useState<Edit|null>(null);
 const editRef=useRef<Edit|null>(null);
 const marksRef=useRef(marks);marksRef.current=marks;
 function setEditor(e:Edit|null){editRef.current=e;setEdit(e)}
 function commit(next:Mark[],keep=false){emitted.current=next;change(next);if(!keep)setSelected([])}
 useEffect(()=>{if(marks!==emitted.current){setSelected([]);setMenu(null);setEditor(null);active.current=null;setGesture(null)}},[marks]);
 useEffect(()=>{if(disabled){active.current=null;setGesture(null);setSelected([]);setMenu(null);setEditor(null)}},[disabled]);
 useEffect(()=>{if(edit)input.current?.focus()},[edit?.index,!!edit]);
 useEffect(()=>{if(!menu)return;const close=(e:PointerEvent)=>{if(e.target instanceof Node&&!menuRef.current?.contains(e.target))setMenu(null)};window.addEventListener("pointerdown",close);return()=>window.removeEventListener("pointerdown",close)},[menu]);
 const point=(e:PE<SVGSVGElement>):Point=>{const r=e.currentTarget.getBoundingClientRect();return{x:clamp((e.clientX-r.left)/Math.max(1,r.width)),y:clamp((e.clientY-r.top)/Math.max(1,r.height))}};
 const group=groupBounds(marks,selected);
 function finishEdit(save:boolean){
  const d=editRef.current;if(!d)return;setEditor(null);
  if(!save||!d.mark.text.trim())return;
  const m={...d.mark,text:d.mark.text.trim()};
  const current=marksRef.current;
  const next=d.index===null?[...current,m]:current.map((old,i)=>i===d.index?m:old);
  commit(next,true);setSelected([d.index??current.length]);
 }
 function down(e:PE<SVGSVGElement>){
  if(disabled||active.current||e.ctrlKey||e.button!==0&&e.button!==2)return;
  if(editRef.current){finishEdit(true);return}
  const p=point(e);setMenu(null);
  let g:Gesture|undefined;
  if(e.button===2)g={id:e.pointerId,start:p,current:p,kind:"select"};
  else if(selected.length===1&&group&&marks[selected[0]]?.kind==="textbox"&&Math.abs(p.x-group.x-group.w)<.014&&Math.abs(p.y-group.y-group.h)<.014)g={id:e.pointerId,start:p,current:p,kind:"resize",indices:selected};
  else if(group&&inside(p,group,.008))g={id:e.pointerId,start:p,current:p,kind:"move",indices:selected};
  else if(tool==="erase"){const i=marks.map(m=>hit(p,m)).lastIndexOf(true);if(i>=0)commit(marks.filter((_,j)=>i!==j));return}
  else if(tool==="read"){setSelected([]);return}
  else if(marks.length>=300)return;
  else if(tool==="text"){setSelected([]);g={id:e.pointerId,start:p,current:p,kind:"box"}}
  else{setSelected([]);g={id:e.pointerId,start:p,current:p,kind:"ink",ink:{kind:"ink",color:tool==="highlight"?"#e6aa00":color,width:tool==="highlight"?Math.min(24,width*3):width,points:[p],highlight:tool==="highlight"}}}
  e.preventDefault();e.stopPropagation();e.currentTarget.focus({preventScroll:true});active.current=g;setGesture(g);e.currentTarget.setPointerCapture(e.pointerId);
 }
 function move(e:PE<SVGSVGElement>){const g=active.current;if(!g||g.id!==e.pointerId)return;const p=point(e);g.current=p;if(g.ink){const last=g.ink.points.at(-1)!;if(g.ink.points.length<1000&&Math.hypot(p.x-last.x,p.y-last.y)>=.001)g.ink={...g.ink,points:[...g.ink.points,p]}}setGesture({...g})}
 function resized(g:Gesture):Mark[]{const index=g.indices?.[0];return marks.map((m,i)=>i===index&&m.kind==="textbox"?{...m,box:{...m.box,w:clamp(g.current.x-m.box.x,.035,1-m.box.x),h:clamp(g.current.y-m.box.y,.035,1-m.box.y)}}:m)}
 function end(e:PE<SVGSVGElement>){
  const g=active.current;if(!g||g.id!==e.pointerId)return;g.current=point(e);active.current=null;setGesture(null);if(disabled)return;
  const click=Math.hypot(g.current.x-g.start.x,g.current.y-g.start.y)<.008;
  if(g.kind==="select"){
   const ids=click?(group&&inside(g.current,group,.008)?selected:marks.flatMap((m,i)=>hit(g.current,m)?[i]:[]).slice(-1)):marks.flatMap((m,i)=>intersects(m,rect(g.start,g.current))?[i]:[]);
   setSelected(ids);setMenu(ids.length?g.current:null);
  }else if(g.kind==="box")setEditor({index:null,mark:{kind:"textbox",box:textRect(g.start,g.current,click),text:"",color,size:clamp(width*4,10,36)}});
  else if(g.kind==="move"&&!click)commit(moveGroup(marks,g.indices??[],g.current.x-g.start.x,g.current.y-g.start.y),true);
  else if(g.kind==="resize"&&!click)commit(resized(g),true);
  else if(g.ink)commit([...marks,g.ink]);
 }
 function cancel(){active.current=null;setGesture(null)}
 function remove(){if(!selected.length)return;commit(marks.filter((_,i)=>!selected.includes(i)));setMenu(null)}
 function editText(){const i=selected[0],m=marks[i];if(selected.length!==1||!m||m.kind==="ink")return;setMenu(null);setEditor({index:i,mark:m.kind==="textbox"?m:{kind:"textbox",box:textRect(m.at,{x:m.at.x+.3,y:m.at.y+.12},true),color:m.color,size:m.size,text:m.text}})}
 function changeStyle(c?:string,w?:number){commit(marks.map((m,i)=>!selected.includes(i)?m:m.kind==="ink"?{...m,color:c??m.color,width:w??m.width}:{...m,color:c??m.color,size:w===undefined?m.size:clamp(w*4,10,36)}),true)}
 const shown=gesture?.kind==="move"?moveGroup(marks,gesture.indices??[],gesture.current.x-gesture.start.x,gesture.current.y-gesture.start.y):gesture?.kind==="resize"?resized(gesture):marks;
 const shownBounds=groupBounds(shown,selected);
 const canEdit=selected.length===1&&!!marks[selected[0]]&&marks[selected[0]].kind!=="ink";
 const styleSize=selected.length===1?marks[selected[0]]?.kind==="ink"?clamp(marks[selected[0]].width,1,8):marks[selected[0]]?clamp(marks[selected[0]].size/4,1,8):width:width;
 return <div style={{position:"absolute",inset:0,pointerEvents:disabled?"none":"auto"}} onContextMenu={e=>{if(!disabled)e.preventDefault()}}>
 <svg ref={svg} tabIndex={0} className={"markup-layer "+(disabled?"passive":"active")} style={{cursor:disabled?"default":gesture?.kind==="move"?"grabbing":selected.length?"move":tool==="text"?"crosshair":tool==="read"?"default":undefined,outline:"none"}} viewBox="0 0 1000 1000" preserveAspectRatio="none" aria-label="Sayfa işaretleme katmanı; sağ tuşla alan seçin" onPointerDown={down} onPointerMove={move} onPointerUp={end} onPointerCancel={cancel} onLostPointerCapture={cancel} onClick={e=>e.stopPropagation()} onKeyDown={e=>{if(e.target!==e.currentTarget)return;if(e.key==="Delete"&&selected.length){e.preventDefault();e.stopPropagation();remove()}if(e.key==="Escape"){e.stopPropagation();cancel();setSelected([]);setMenu(null)}}}>
 {shown.map((m,i)=>edit?.index===i?null:drawMark(m,i))}
 {gesture?.ink&&drawMark(gesture.ink,marks.length)}
 {shownBounds&&!edit&&outline(shownBounds,false)}
 {shownBounds&&selected.length===1&&shown[selected[0]]?.kind==="textbox"&&!edit&&<rect x={(shownBounds.x+shownBounds.w)*1000-5} y={(shownBounds.y+shownBounds.h)*1000-5} width={10} height={10} fill="#2463eb"/>}
 {gesture&&(gesture.kind==="select"||gesture.kind==="box")&&outline(rect(gesture.start,gesture.current))}
 {edit&&<foreignObject x={edit.mark.box.x*1000} y={edit.mark.box.y*1000} width={edit.mark.box.w*1000} height={edit.mark.box.h*1000} onPointerDown={e=>e.stopPropagation()} onPointerMove={e=>e.stopPropagation()} onPointerUp={e=>e.stopPropagation()} onClick={e=>e.stopPropagation()}>
 <textarea ref={input} aria-label="Sayfa üzerindeki metin kutusu" placeholder="Buraya yaz…" maxLength={1000} value={edit.mark.text} onChange={e=>setEditor({...edit,mark:{...edit.mark,text:e.target.value}})} onBlur={()=>finishEdit(true)} onKeyDown={e=>{e.stopPropagation();if(e.key==="Escape"){e.preventDefault();finishEdit(false);svg.current?.focus()}else if(e.key==="Enter"&&(e.ctrlKey||e.metaKey)){e.preventDefault();finishEdit(true);svg.current?.focus()}}} style={{display:"block",width:"100%",height:"100%",boxSizing:"border-box",padding:0,resize:"none",border:"1.5px solid #2463eb",outline:"none",background:"rgba(255,255,255,.94)",color:edit.mark.color,fontSize:edit.mark.size,lineHeight:1.2,overflowWrap:"anywhere",fontFamily:"inherit"}}/>
 </foreignObject>}
 </svg>
 {menu&&!disabled&&<div ref={menuRef} role="group" aria-label="Seçili işaretler menüsü" style={{position:"absolute",left:menu.x*100+"%",top:menu.y*100+"%",transform:`translate(${menu.x>.65?"-100%":"0"},${menu.y>.65?"-100%":"0"})`,zIndex:20,minWidth:180,padding:8,display:"grid",gap:5,border:"1px solid var(--line)",background:"var(--bg)",color:"var(--text)",borderRadius:8,boxShadow:"0 4px 18px #0003"}} onPointerDown={e=>e.stopPropagation()} onClick={e=>e.stopPropagation()}>
 <strong className="small">{selected.length} işaret seçildi</strong>
 {canEdit&&<button className="compact-button" onClick={editText}><Type size={15}/> Metni düzenle</button>}
 <div className="markup-colors">{colors.map(c=><button key={c} title={"Seçili işaretlerin rengini değiştir: "+c} aria-label={"Renk "+c} style={{background:c}} onClick={()=>changeStyle(c)}/>)}</div>
 <label className="small">Kalınlık / yazı boyutu <input type="range" min={1} max={8} key={selected.join(",")+":"+styleSize} defaultValue={styleSize} onPointerUp={e=>changeStyle(undefined,Number(e.currentTarget.value))} onKeyUp={e=>changeStyle(undefined,Number(e.currentTarget.value))}/></label>
 <button className="compact-button" onClick={()=>{setMenu(null);svg.current?.focus()}}>Taşı (sol tuşla sürükle)</button>
 <button className="compact-button" onClick={remove}><Trash2 size={15}/> Seçileni sil</button>
 <button className="compact-button" onClick={()=>{setSelected([]);setMenu(null)}}>Seçimi kaldır</button>
 </div>}
 </div>
}
export function MarkupTools({tool,setTool,color,setColor,width,setWidth,undo,redo,clear,save,dirty,busy,ready,canUndo,canRedo}:{tool:Tool;setTool:(t:Tool)=>void;color:string;setColor:(s:string)=>void;width:number;setWidth:(n:number)=>void;undo:()=>void;redo:()=>void;clear:()=>void;save:()=>void;dirty:boolean;busy:boolean;ready:boolean;canUndo:boolean;canRedo:boolean}){
 const tools=[["read","Oku",MousePointer2],["pen","Kalem",Pen],["highlight","Fosforlu kalem",Highlighter],["text","Sayfada metin kutusu çiz",Type],["erase","Silgi",Eraser]] as const;
 return <div className="markup-tools" aria-label="Sayfa işaretleme araçları">{tools.map(([id,name,Icon])=><button key={id} className="icon-button" title={name} aria-label={name} aria-pressed={tool===id} disabled={!ready||busy} onClick={()=>setTool(id)}><Icon size={18}/></button>)}<span className="toolbar-separator"/><div className="markup-colors">{colors.map(c=><button key={c} title={c} aria-label={"Renk "+c} aria-pressed={color===c} disabled={!ready||busy} style={{background:c}} onClick={()=>setColor(c)}/>)}</div><label className="markup-width">{tool==="text"?"Yazı":"Uç"} <input type="range" aria-label={tool==="text"?"Yazı boyutu":"Kalem kalınlığı"} min={1} max={8} value={width} disabled={!ready||busy} onChange={e=>setWidth(Number(e.target.value))}/></label>{tool==="text"&&<span className="small muted">Sayfada kutu çiz veya tıkla</span>}<button className="icon-button" title="Geri al" aria-label="Geri al" disabled={!ready||busy||!canUndo} onClick={undo}><Undo2 size={17}/></button><button className="icon-button" title="Yinele" aria-label="Yinele" disabled={!ready||busy||!canRedo} onClick={redo}><Redo2 size={17}/></button><button className="icon-button" title="Sayfa çizimlerini temizle" aria-label="Sayfa çizimlerini temizle" disabled={!ready||busy} onClick={()=>{if(window.confirm("Bu sayfadaki kalem ve yazı işaretleri temizlensin mi?"))clear()}}><Trash2 size={17}/></button><button className="compact-button" disabled={!ready||busy||!dirty} onClick={save}><Save size={15}/>{busy?"Kaydediliyor…":"İşaretleri kaydet"}</button><span className="small muted">{dirty?"Kaydedilmedi":ready?"Yerel işaretler":"Yükleniyor…"}</span></div>
}

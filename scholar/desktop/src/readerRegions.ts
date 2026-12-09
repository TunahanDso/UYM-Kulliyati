import type {PDFPageProxy} from "pdfjs-dist";
export type BoxRegion={x:number;y:number;w:number;h:number;kind?:"box"|"formula"|"graph"|"figure";label?:string};
export type PixelPage={width:number;height:number;data:Uint8ClampedArray};
/** Conservative detection of full-width coloured editorial header + tinted body. Normalized coordinates. */
export function detectEditorialBoxes({width:w,height:h,data}:PixelPage):BoxRegion[]{
 if(w<100||h<100||data.length!==w*h*4)return [];
 const dark=(i:number)=>{const r=data[i],g=data[i+1],b=data[i+2];return Math.max(r,g,b)<205&&Math.min(r,g,b)<165&&Math.max(r,g,b)-Math.min(r,g,b)>=18};
 const tinted=(i:number)=>{const r=data[i],g=data[i+1],b=data[i+2],lo=Math.min(r,g,b),hi=Math.max(r,g,b);return lo<250&&(hi-lo>=4||lo<242)};
 const rows:{y:number;l:number;r:number}[]=[];
 for(let y=1;y<h-1;y++){
  let l=w,r=-1,n=0;
  for(let x=Math.floor(w*.055);x<Math.ceil(w*.945);x++)if(dark((y*w+x)*4)){l=Math.min(l,x);r=x;n++}
  if(r-l>=w*.48&&r-l<=w*.89&&n>=w*.29&&l>=w*.055&&r<=w*.945)rows.push({y,l,r});
 }
 const bands:{top:number;bottom:number;l:number;r:number;n:number}[]=[];
 for(const row of rows){const last=bands[bands.length-1];if(last&&row.y-last.bottom<=2&&Math.abs(row.l-last.l)<w*.045&&Math.abs(row.r-last.r)<w*.045){last.bottom=row.y;last.l=Math.min(last.l,row.l);last.r=Math.max(last.r,row.r);last.n++}else bands.push({top:row.y,bottom:row.y,l:row.l,r:row.r,n:1})}
 const out:BoxRegion[]=[];
 for(const band of bands){
  const head=band.bottom-band.top+1;if(head<3||head>h*.065||band.n<3)continue;
  if(out.some(b=>band.top/h<b.y+b.h&&band.top/h>=b.y))continue;
  let end=band.bottom,empty=0,bodyRows=0;const limit=Math.min(h-2,band.bottom+Math.round(h*.85));
  for(let y=band.bottom+1;y<=limit;y++){
   let count=0;for(let j=0;j<32;j++){const x=Math.round(band.l+(band.r-band.l)*(.035+.93*j/31));if(tinted((y*w+x)*4))count++}
   if(count>=19){end=y;empty=0;bodyRows++}else if(++empty>=4)break;
  }
  if(bodyRows<Math.max(10,Math.round(head*.65))||empty<4)continue;
  const pad=2,left=Math.max(0,band.l-pad),top=Math.max(0,band.top-pad),right=Math.min(w,band.r+pad+1),bottom=Math.min(h,end+pad+1);
  out.push({x:left/w,y:top/h,w:(right-left)/w,h:(bottom-top)/h});
  if(out.length>=18)break;
 }
 return out;
}
export function scanEditorialCanvas(canvas:HTMLCanvasElement):BoxRegion[]{
 const w=Math.min(640,canvas.width),h=Math.max(1,Math.round(canvas.height*w/canvas.width));if(!w||h>1800)return [];
 const scan=document.createElement("canvas");scan.width=w;scan.height=h;
 const ctx=scan.getContext("2d",{willReadFrequently:true});if(!ctx)return [];
 ctx.drawImage(canvas,0,0,w,h);return detectEditorialBoxes(ctx.getImageData(0,0,w,h));
}
export function motionAllowed(){return document.documentElement.dataset.motion==="on"&&!window.matchMedia("(prefers-reduced-motion: reduce)").matches}
export function snapshotPage(canvas:HTMLCanvasElement):HTMLCanvasElement|null{
 if(!canvas.width||!canvas.height)return null;
 const scale=Math.min(1,1200/canvas.width,Math.sqrt(1800000/(canvas.width*canvas.height)));
 const copy=document.createElement("canvas");copy.width=Math.max(1,Math.round(canvas.width*scale));copy.height=Math.max(1,Math.round(canvas.height*scale));
 const ctx=copy.getContext("2d",{alpha:false});if(!ctx)return null;ctx.drawImage(canvas,0,0,copy.width,copy.height);return copy;
}
export function animatePageTurn(frame:HTMLElement,old:HTMLCanvasElement,direction:number):()=>void{
 old.className="reader-turn-sheet";old.setAttribute("aria-hidden","true");
 const layer=document.createElement("div");layer.className="reader-paper-transition";layer.setAttribute("aria-hidden","true");layer.append(old);frame.append(layer);
 const reveal=(p:number)=>direction>0?`polygon(0 0, ${p}% 0, ${Math.max(0,p-3)}% 28%, ${Math.max(0,p-4)}% 55%, ${Math.max(0,p-2)}% 81%, ${p}% 100%, 0 100%)`:`polygon(${100-p}% 0,100% 0,100% 100%,${100-p}% 100%,${Math.min(100,103-p)}% 81%,${Math.min(100,104-p)}% 55%,${Math.min(100,103-p)}% 28%)`;
 const animation=layer.animate([{clipPath:reveal(104),opacity:1,transform:"translateX(0)"},{clipPath:reveal(60),opacity:.96,transform:`translateX(${-direction*3}px)`,offset:.48},{clipPath:reveal(12),opacity:.6,transform:`translateX(${-direction*7}px)`,offset:.84},{clipPath:reveal(0),opacity:0,transform:`translateX(${-direction*9}px)`}],{duration:280,easing:"cubic-bezier(.25,.72,.25,1)",fill:"forwards"});
 let cleaned=false;const clean=()=>{if(cleaned)return;cleaned=true;layer.remove();animation.cancel()};animation.onfinish=clean;animation.oncancel=clean;return clean;
}

/** Read native PDF text coordinates. Equation number and caption detection is conservative.
 * It does not reconstruct LaTeX or infer missing plot data. */
export async function scanNativeMaterials(page:PDFPageProxy):Promise<BoxRegion[]>{
 const viewport=page.getViewport({scale:1}),content=await page.getTextContent();
 const tokens:{x:number;y:number;w:number;h:number;text:string}[]=[];
 for(const item of content.items){
  if(!("str" in item)||!item.str.trim())continue;
  const [x,y]=viewport.convertToViewportPoint(item.transform[4],item.transform[5]);
  const h=Math.max(3,item.height||Math.hypot(item.transform[2],item.transform[3]));
  if(![x,y,h,item.width].every(Number.isFinite)||item.width<=0)continue;
  tokens.push({x,y:y-h,w:item.width,h,text:item.str});
 }
 tokens.sort((a,b)=>a.y-b.y||a.x-b.x);
 const rows:typeof tokens[]=[];
 for(const t of tokens){const row=rows[rows.length-1];if(row&&Math.abs(t.y-row[0].y)<Math.max(3,Math.min(t.h,row[0].h)*.45))row.push(t);else rows.push([t])}
 const lines=rows.map(row=>{row.sort((a,b)=>a.x-b.x);const x=Math.min(...row.map(t=>t.x)),y=Math.min(...row.map(t=>t.y)),right=Math.max(...row.map(t=>t.x+t.w)),bottom=Math.max(...row.map(t=>t.y+t.h));return {x,y,right,bottom,text:row.map(t=>t.text).join(" ").trim(),row}});
 const out:BoxRegion[]=[];
 const push=(kind:BoxRegion["kind"],label:string,x:number,y:number,right:number,bottom:number)=>{const l=Math.max(0,x-5),t=Math.max(0,y-5),rr=Math.min(viewport.width,right+5),bb=Math.min(viewport.height,bottom+5);if(rr>l&&bb>t)out.push({kind,label,x:l/viewport.width,y:t/viewport.height,w:(rr-l)/viewport.width,h:(bb-t)/viewport.height})};
 for(let i=0;i<lines.length;i++){
  const l=lines[i],eq=l.text.match(/\(\s*\d+(?:\s*\.\s*\d+){1,3}\s*\)\s*$/);
  // Require a right-aligned equation number and a distinct expression on the same row.
  if(eq&&l.right>viewport.width*.72&&l.row.length>=2&&l.text.slice(0,eq.index).trim().length>=2&&l.x>viewport.width*.16){
   push("formula","Denklem "+eq[0].replace(/\s/g,""),l.x,l.y,l.right,l.bottom);
   continue;
  }
  const cap=l.text.match(/^(Şekil|Grafik|Figure)\s+\d+(?:[.\-]\d+)*\s*[:.\-]?/i);
  if(!cap)continue;
  const label=l.text.slice(0,150),prev=lines[i-1],gap=prev?l.y-prev.bottom:0;
  // Only include a preceding graphical area when an actual vertical text gap is present.
  // Otherwise expose the caption alone; manual area selection remains available.
  const top=gap>viewport.height*.065&&gap<viewport.height*.62?prev.bottom+5:l.y;
  push(/^grafik/i.test(cap[1])?"graph":"figure",label+(top===l.y?" (başlık)":""),top===l.y?l.x:viewport.width*.1,top,top===l.y?l.right:viewport.width*.9,l.bottom);
  if(out.length>=45)break;
 }
 return out;
}

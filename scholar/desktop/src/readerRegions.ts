import type {PDFPageProxy} from "pdfjs-dist";
import type {LivingElement,LivingAsset} from "./livingPackage";
export type BoxRegion={x:number;y:number;w:number;h:number;kind?:"box"|"formula"|"graph"|"figure";label?:string;description?:string;element?:LivingElement;asset?:LivingAsset;bookId?:string;release?:string};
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
/** Legacy compatibility: text supplies identity and context, rendered pixels supply geometry.
 * No caption-only figure is advertised as a figure. All crop coordinates are normalized. */
export async function scanNativeMaterials(page:PDFPageProxy,canvas?:HTMLCanvasElement):Promise<BoxRegion[]>{
 const viewport=page.getViewport({scale:1}),W=viewport.width,H=viewport.height;
 if(viewport.rotation%360!==0)return [];
 let pixels:ImageData|undefined;
 if(canvas?.width&&canvas.height){try{const a=document.createElement("canvas");a.width=Math.min(640,canvas.width);a.height=Math.round(canvas.height*a.width/canvas.width);if(a.height<=1800){const c=a.getContext("2d",{willReadFrequently:true});if(c){c.drawImage(canvas,0,0,a.width,a.height);pixels=c.getImageData(0,0,a.width,a.height)}}}catch{}}
 const content=await page.getTextContent();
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

 // Rows containing actual ink, excluding the outer page margin. Used to expand fractions and diagrams.
 const ink=(y:number,x1:number,x2:number)=>{if(!pixels)return 0;const p=pixels,py=Math.max(0,Math.min(p.height-1,Math.round(y/H*p.height)));let n=0;for(let x=Math.max(0,Math.floor(x1/W*p.width));x<Math.min(p.width,Math.ceil(x2/W*p.width));x++){const i=(py*p.width+x)*4;if(Math.min(p.data[i],p.data[i+1],p.data[i+2])<205)n++}return n};
 const push=(kind:BoxRegion["kind"],label:string,description:string|undefined,x:number,y:number,right:number,bottom:number)=>{const l=Math.max(0,x-7),t=Math.max(0,y-7),rr=Math.min(W,right+7),bb=Math.min(H,bottom+7);if(rr>l&&bb>t)out.push({kind,label,description,x:l/W,y:t/H,w:(rr-l)/W,h:(bb-t)/H})};
 const prose=(l:typeof lines[number])=>l.text.length>=12&&/[A-Za-zÇĞİÖŞÜçğıöşü]{4}/.test(l.text)&&!/^\(?\d+(?:\.\d+)+\)?\s*$/.test(l.text)&&l.x<W*.36;
 for(let i=0;i<lines.length;i++){
  const l=lines[i],eq=l.text.match(/\(\s*\d+(?:\s*\.\s*\d+){1,3}\s*\)\s*$/);
  if(eq&&l.right>W*.72&&l.row.length>=2&&l.text.slice(0,eq.index).trim().length>=2&&l.x>W*.16){
   const number=eq[0].replace(/\s/g,"");
   const above=lines.slice(0,i).reverse().find(p=>p.bottom<l.y-1&&prose(p)&&l.y-p.bottom<H*.12);
   const below=lines.slice(i+1).find(p=>p.y>l.bottom+1&&prose(p)&&p.y-l.bottom<H*.12);
   const context=above&&above.text.length<=180?above.text:undefined;
   // Include adjacent math glyphs (limits, numerator and denominator), bounded by nearby prose.
   const upper=Math.max(0,above?above.bottom+2:l.y-35),lower=Math.min(H,below?below.y-2:l.bottom+35);
   let top=Math.max(upper,l.y-15),bottom=Math.min(lower,l.bottom+15),left=Math.max(W*.08,l.x-15);
   for(const t of tokens){if(t.x>W*.16&&t.x<W*.84&&t.y>=upper&&t.y+t.h<=lower&&Math.abs(t.y-l.y)<42){top=Math.min(top,t.y);bottom=Math.max(bottom,t.y+t.h);left=Math.min(left,t.x)}}
   if(pixels){for(let y=Math.floor(Math.max(upper,l.y-40));y<Math.min(lower,l.bottom+40);y++){if(ink(y,left,Math.min(W*.88,l.right))>0){top=Math.min(top,y);bottom=Math.max(bottom,y+1)}}}
   push("formula","Denklem "+number,context,left,top,l.right,bottom);
   continue;
  }
  // Require the colon after the number: prose references such as "Şekil 3.1'de" are not captions.
  const cap=l.text.match(/^(Şekil|Grafik|Figure|Graph)\s+(\d+(?:[.\-]\d+)*)\s*:\s*(.*)$/i);
  if(!cap||!pixels)continue;
  // Walk upward from caption through dense diagram rows, including internal labels,
  // stopping at a real blank separation or a previous prose line. Fail closed if not a graphic.
  let top=l.y,first=false,blank=0,inkRows=0,wideRows=0;
  const limit=Math.max(H*.065,l.y-H*.65),x1=W*.09,x2=W*.91;
  for(let y=Math.floor(l.y-3);y>=limit;y--){
   const n=ink(y,x1,x2);
   if(n>=2){first=true;blank=0;top=y;inkRows++;if(n>=Math.max(12,pixels.width*.13))wideRows++}
   else{blank++;if(first&&blank>Math.max(10,H*.018))break;if(!first&&blank>H*.065)break}
  }
  if(inkRows<Math.max(12,H*.035)||wideRows<3||l.y-top<H*.045)continue;
  const kind=/^(grafik|graph)$/i.test(cap[1])?"graph":"figure";
  push(kind,cap[1]+" "+cap[2],cap[3].slice(0,180)||undefined,x1,top,x2,l.bottom);
  if(out.length>=45)break;
 }
 return out;
}

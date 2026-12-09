export type BoxRegion={x:number;y:number;w:number;h:number};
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
 old.className="reader-turn-sheet";old.setAttribute("aria-hidden","true");frame.append(old);
 const animation=old.animate([{transform:"perspective(1400px) rotateY(0deg)",opacity:1,filter:"brightness(1)"},{transform:"perspective(1400px) rotateY("+(-direction*52)+"deg)",opacity:1,filter:"brightness(.9)",offset:.58},{transform:"perspective(1400px) rotateY("+(-direction*96)+"deg)",opacity:0,filter:"brightness(.75)"}],{duration:320,easing:"cubic-bezier(.22,.65,.3,1)",fill:"forwards"});
 old.style.transformOrigin=direction>0?"left center":"right center";
 let cleaned=false;const clean=()=>{if(cleaned)return;cleaned=true;old.remove();animation.cancel()};animation.onfinish=clean;animation.oncancel=clean;return clean;
}

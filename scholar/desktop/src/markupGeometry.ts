export type Point={x:number;y:number};
export type Rect={x:number;y:number;w:number;h:number};
export type Ink={kind:"ink";color:string;width:number;points:Point[];highlight:boolean};
export type LegacyText={kind:"text";color:string;at:Point;text:string;size:number};
export type TextBox={kind:"textbox";color:string;box:Rect;text:string;size:number};
export type Mark=Ink|LegacyText|TextBox;
export const clamp=(v:number,min=0,max=1)=>Math.max(min,Math.min(max,v));
export function rect(a:Point,b:Point):Rect{return {x:Math.min(a.x,b.x),y:Math.min(a.y,b.y),w:Math.abs(b.x-a.x),h:Math.abs(b.y-a.y)}}
export function inside(p:Point,r:Rect,pad=0){return p.x>=r.x-pad&&p.x<=r.x+r.w+pad&&p.y>=r.y-pad&&p.y<=r.y+r.h+pad}
export function overlap(a:Rect,b:Rect){return a.x<=b.x+b.w&&a.x+a.w>=b.x&&a.y<=b.y+b.h&&a.y+a.h>=b.y}
export function bounds(m:Mark):Rect{
 if(m.kind==="textbox")return m.box;
 if(m.kind==="text")return {x:m.at.x,y:m.at.y,w:Math.max(.001,Math.min(1-m.at.x,m.text.length*m.size/1700)),h:Math.max(.001,Math.min(1-m.at.y,m.size/1000*1.4))};
 const xs=m.points.map(p=>p.x),ys=m.points.map(p=>p.y),pad=m.width/2000;
 const x=clamp(Math.min(...xs)-pad),y=clamp(Math.min(...ys)-pad);
 return {x,y,w:clamp(Math.max(...xs)+pad)-x,h:clamp(Math.max(...ys)+pad)-y};
}
export function groupBounds(marks:Mark[],indices:number[]):Rect|null{
 const bs=indices.flatMap(i=>marks[i]?[bounds(marks[i])]:[]);
 if(!bs.length)return null;
 const x=Math.min(...bs.map(b=>b.x)),y=Math.min(...bs.map(b=>b.y));
 return {x,y,w:Math.max(...bs.map(b=>b.x+b.w))-x,h:Math.max(...bs.map(b=>b.y+b.h))-y};
}
function distance(p:Point,a:Point,b:Point){const x=b.x-a.x,y=b.y-a.y;const t=clamp(((p.x-a.x)*x+(p.y-a.y)*y)/(x*x+y*y||1));return Math.hypot(p.x-a.x-t*x,p.y-a.y-t*y)}
export function hit(p:Point,m:Mark){return m.kind!=="ink"?inside(p,bounds(m),.008):m.points.some((a,i)=>distance(p,a,m.points[i+1]??a)<Math.max(.008,m.width/1800))}
function segmentIntersects(a:Point,b:Point,r:Rect){
 let lo=0,hi=1;
 for(const [start,delta,min,max] of [[a.x,b.x-a.x,r.x,r.x+r.w],[a.y,b.y-a.y,r.y,r.y+r.h]]){
  if(delta===0){if(start<min||start>max)return false;continue}
  const t1=(min-start)/delta,t2=(max-start)/delta;lo=Math.max(lo,Math.min(t1,t2));hi=Math.min(hi,Math.max(t1,t2));if(lo>hi)return false;
 }
 return true;
}
export function intersects(m:Mark,r:Rect){
 if(m.kind!=="ink")return overlap(bounds(m),r);
 const pad=m.width/2000,expanded={x:r.x-pad,y:r.y-pad,w:r.w+2*pad,h:r.h+2*pad};
 return m.points.some((a,i)=>segmentIntersects(a,m.points[i+1]??a,expanded));
}
export function moveGroup(marks:Mark[],indices:number[],dx:number,dy:number):Mark[]{
 const b=groupBounds(marks,indices);if(!b)return marks;
 dx=clamp(dx,-b.x,Math.max(-b.x,1-b.x-b.w));dy=clamp(dy,-b.y,Math.max(-b.y,1-b.y-b.h));
 const selected=new Set(indices),shift=(p:Point)=>({x:clamp(p.x+dx),y:clamp(p.y+dy)});
 return marks.map((m,i)=>!selected.has(i)?m:m.kind==="ink"?{...m,points:m.points.map(shift)}:m.kind==="text"?{...m,at:shift(m.at)}:{...m,box:{...m.box,...shift(m.box)}});
}
export function textRect(a:Point,b:Point,click=false):Rect{
 const r=rect(a,b),w=click?.3:Math.max(.035,r.w),h=click?.12:Math.max(.035,r.h);
 return {x:clamp(r.x,0,1-w),y:clamp(r.y,0,1-h),w,h};
}

import type {BoxRegion} from "./readerRegions";
export type LivingAsset={id:string;role:string;name:string;sha256:string;bytes:number;media_type:string};
export type LivingElement={id:string;kind:"formula"|"figure"|"graph"|"box";page:number;rect:[number,number,number,number];title:string;description:string;source:{file:string;start:number;end:number;sha256:string};latex?:string;asset_sha256?:string};
export type ReadingBlock={kind:"paragraph"|"heading"|"code";text:string;source:LivingElement["source"]}|{kind:"material";element_id:string};
export type ReadingPage={page:number;coverage:"complete_reviewed";blocks:ReadingBlock[]};
export type LivingPackage={schema_version:1;book_id:string;version:string;source_commit:string;pdf_sha256:string;pages:number;elements:LivingElement[];assets:LivingAsset[];reading_pages?:ReadingPage[]};
export function pageMaterials(pack:LivingPackage|null,page:number,legacy:BoxRegion[]):BoxRegion[]{
 if(!pack)return legacy;
 const native:BoxRegion[]=pack.elements.filter(e=>e.page===page).map(e=>({x:e.rect[0],y:e.rect[1],w:e.rect[2],h:e.rect[3],kind:e.kind,label:e.title,description:e.description,element:e,asset:pack.assets.find(a=>a.sha256===e.asset_sha256),bookId:pack.book_id,release:pack.pdf_sha256}));
 // Reviewed coordinates override approximated crops, without hiding unrelated legacy items.
 const overlaps=(a:BoxRegion,b:BoxRegion)=>{const w=Math.max(0,Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x)),h=Math.max(0,Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y));return a.kind===b.kind&&w*h>Math.min(a.w*a.h,b.w*b.h)*.35};
 return [...native,...legacy.filter(l=>!native.some(n=>overlaps(n,l)))].sort((a,b)=>a.y-b.y||a.x-b.x);
}

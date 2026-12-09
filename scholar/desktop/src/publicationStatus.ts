export type PublicationKind="final"|"preview"|"eligible"|"writing"|"planned";
export function publicationStatus(p:{available:boolean;activeVersion?:string|null;serverTitle?:string;previewVersion?:string|null;included:number;total:number}):{kind:PublicationKind;label:string}{
 if(p.available){
   const isPreview=p.activeVersion!=null?p.activeVersion.startsWith("0."):!!p.previewVersion||!!p.serverTitle?.endsWith(" — Geliştirme baskısı");
   return isPreview?{kind:"preview",label:"Geliştirme baskısı"}:{kind:"final",label:"Yayında"};
 }
 if(p.total>0&&p.included*5>=p.total)return {kind:"eligible",label:"Önizleme bekliyor"};
 return p.included>0?{kind:"writing",label:"Geliştiriliyor"}:{kind:"planned",label:"Planlandı"};
}

import {useEffect,useRef,useState} from "react";
import {Headphones} from "lucide-react";
export type ReaderAudioAsset={bookId:string;release:string;title:string;url:string};
/** Real media only: callers provide an authorized release-bound asset, never a fabricated timeline. */
export function ReaderAudioTransport({asset,rate,setRate}:{asset:ReaderAudioAsset;rate:string;setRate:(v:string)=>void}){
 const audio=useRef<HTMLAudioElement>(null),[error,setError]=useState(false);
 useEffect(()=>{if(audio.current)audio.current.playbackRate=Number(rate)},[rate]);
 return <div className="reader-audio-transport"><Headphones size={19}/><div><strong>{asset.title}</strong><small>{error?"Ses yüklenemedi":"Sesli öğrenme"}</small></div><audio ref={audio} controls preload="metadata" src={asset.url} onError={()=>setError(true)} onLoadedMetadata={()=>{setError(false);if(audio.current)audio.current.playbackRate=Number(rate)}} aria-label="Kitap ses oynatıcısı"/><select aria-label="Dinleme hızı" value={rate} onChange={e=>setRate(e.target.value)}>{["0.75","1","1.25","1.5","2"].map(x=><option key={x} value={x}>{x}×</option>)}</select></div>
}

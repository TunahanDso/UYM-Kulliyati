import {useEffect,useState} from "react";
import Updates from "./Updates";
import {Check,Monitor,Palette} from "lucide-react";
export const themes=[
  {id:"light",name:"Porcelain",description:"Temiz, nötr ve yüksek kontrastlı aydınlık.",colors:["#f3f5f8","#ffffff","#17304c","#176b88"]},
  {id:"dark",name:"Midnight",description:"Dengeli gece çalışma ortamı.",colors:["#10141c","#19222e","#f4f5f7","#d7b77c"]},
  {id:"sepia",name:"Parchment",description:"Sıcak, kâğıt tonlarında çalışma ortamı.",colors:["#f2eadc","#fff9ed","#3e3024","#80532d"]},
  {id:"slate",name:"Graphite",description:"Nötr gri ve soğuk mavi vurgu.",colors:["#20242a","#2b3038","#eff3f7","#99c8ef"]}
] as const;
export type Theme=typeof themes[number]["id"];
export type Appearance={theme:Theme;motion:boolean};
export function useAppearance(){
  const [appearance,setAppearance]=useState<Appearance>(()=>{
    const fallback:Appearance={theme:matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light",motion:true};
    try{const v=JSON.parse(localStorage.getItem("uym.appearance.v1")??"null");if(v&&themes.some(t=>t.id===v.theme)&&typeof v.motion==="boolean")return v;}catch{}
    return fallback;
  });
  useEffect(()=>{
    document.documentElement.dataset.theme=appearance.theme;
    document.documentElement.dataset.motion=appearance.motion?"on":"off";
    try{localStorage.setItem("uym.appearance.v1",JSON.stringify(appearance))}catch{}
  },[appearance]);
  return [appearance,setAppearance] as const;
}
export function AppearanceSettings({value,onChange}:{value:Appearance;onChange:(v:Appearance)=>void}){
  return <><div className="page-head"><div><div className="eyebrow">TERCİHLER</div><h1>Ayarlar</h1><p>Çalışma alanını kendine göre düzenle.</p></div></div>
  <section className="settings-section"><h2><Palette size={19}/> Görünüm</h2><p>Uygulamanın renk paleti. PDF'nin özgün renkleri korunur.</p><div className="theme-grid">{themes.map(t=><button key={t.id} className={"theme-card"+(value.theme===t.id?" chosen":"")} aria-pressed={value.theme===t.id} onClick={()=>onChange({...value,theme:t.id})}><div className="theme-preview" style={{background:t.colors[0],color:t.colors[2]}}><div style={{background:t.colors[1]}}><i style={{background:t.colors[3]}}/><i/><i/></div><section><b>Scholar</b><span style={{background:t.colors[1]}}>UYM</span><span style={{background:t.colors[3],height:4}}/></section></div><strong>{t.name}{value.theme===t.id&&<Check size={16}/>}</strong><small>{t.description}</small></button>)}</div></section>
  <section className="settings-section"><h2><Monitor size={19}/> Erişilebilirlik</h2><label className="setting-toggle"><span><strong>Arayüz animasyonları</strong><small>Sayfa dönüşü, içerik büyütme ve panel geçişlerini yumuşatır. Sistem hareket azaltma tercihi her zaman önceliklidir.</small></span><input type="checkbox" checked={value.motion} onChange={e=>onChange({...value,motion:e.target.checked})}/></label></section>
  <Updates/><section className="settings-section"><h2>Uygulama hakkında</h2><p>UYM Scholar · Staging · 0.3.3</p><p>Tercihler bu cihazda saklanır; kişisel çalışma verileri hesap bazlı yerel veri tabanındadır.</p></section></>
}

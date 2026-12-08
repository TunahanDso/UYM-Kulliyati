import {useState} from "react";
import {BookOpen,LockKeyhole,Clock,CheckCircle2,Search} from "lucide-react";
import {catalog,contents} from "./catalog";
export type CatalogBook={book_id:string;title:string;editorial:string;available:boolean};
export default function Catalog({published,member,query,select}:{published:{book_id:string;title:string}[];member:boolean;query:string;select:(b:CatalogBook)=>void}){
 const [filter,setFilter]=useState<"all"|"published"|"waiting"|"planned">("all");
 const [compact,setCompact]=useState(false);
 const live=new Map(published.map(b=>[b.book_id,b]));
 const books=catalog.map(b=>({...b,title:live.get(b.book_id)?.title??b.title,available:live.has(b.book_id)}));
 const norm=(s:string)=>s.toLocaleLowerCase("tr");
 const visible=books.filter(b=>norm(b.book_id+" "+b.title).includes(norm(query))&&(filter==="all"||(filter==="published"?b.available:filter==="waiting"?!b.available&&b.editorial.startsWith("Tamamlandı"):!b.available&&!b.editorial.startsWith("Tamamlandı"))));
 return <><div className="page-head"><div><div className="eyebrow">UYM KÜLLİYATI</div><h1>Kütüphane</h1><p>50 ciltlik mühendislik koleksiyonunu keşfet.</p></div><span className="count">{published.length} / 50 katalogda yayında</span></div>
 <div className="catalog-filters">{([{id:"all",name:"Tümü",n:50},{id:"published",name:"Yayında",n:books.filter(b=>b.available).length},{id:"waiting",name:"Yayın bekliyor",n:books.filter(b=>!b.available&&b.editorial.startsWith("Tamamlandı")).length},{id:"planned",name:"Planlandı",n:books.filter(b=>!b.available&&!b.editorial.startsWith("Tamamlandı")).length}] as const).map(f=><button key={f.id} className="compact-button" aria-pressed={filter===f.id} onClick={()=>setFilter(f.id)}>{f.name} <small>{f.n}</small></button>)}<span className="spacer"/><button className="compact-button" aria-pressed={compact} onClick={()=>setCompact(v=>!v)}>{compact?"Kart görünümü":"Liste görünümü"}</button></div>
 <div className={"full-catalog"+(compact?" compact":"")}>{visible.map(b=><button key={b.book_id} className={"catalog-card"+(!b.available?" upcoming":"")} onClick={()=>select(b)}><div className="catalog-cover"><span>{b.book_id}</span><BookOpen size={30} strokeWidth={1.2}/><strong>{b.title}</strong></div><div className="catalog-info"><small>{b.book_id}</small><h3>{b.title}</h3><span className="catalog-state">{b.available?<CheckCircle2 size={15}/>:<Clock size={15}/>} {b.available?"Yayında":b.editorial.startsWith("Tamamlandı")?"Yayın bekliyor":"Planlandı"}</span><span className="small muted">{b.available?(member?"Okumaya hazır":"Üyelik gerekli"):contents[b.book_id]?"İçerik önizlemesi":"Katalog bilgisi"}</span></div></button>)}</div>{!visible.length&&<div className="empty"><Search size={30}/><p>Bu filtreye uygun kitap bulunamadı.</p></div>}</>
}
export function CatalogDetails({book,member,open,close}:{book:CatalogBook;member:boolean;open:()=>void;close:()=>void}){
 const chapters=contents[book.book_id];
 return <><div className="eyebrow">{book.book_id}</div><h2>{book.title}</h2><p>{book.available?(member?"Yayımlanan sürümü açabilirsin.":"Okumak için aktif üyelik gerekiyor."):book.editorial.startsWith("Tamamlandı")?"Kitap tamamlandı, dijital yayın henüz açılmadı.":"Bu cilt katalog planında yer alıyor; yayın tarihi açıklanmadı."}</p>
 {chapters?<><h3 className="detail-heading">{book.book_id==="UYM-003"?"Kitap kısımları":"Bölümler"}</h3><ol className="catalog-chapters">{chapters.map(t=><li key={t}>{t}</li>)}</ol></>:<p className="small">Onaylanmış bölüm listesi henüz katalogda bulunmuyor.</p>}
 {book.available&&member?<button className="primary" onClick={open}>Kitabı oku <BookOpen size={18}/></button>:<p className="note"><LockKeyhole size={16}/> PDF erişimi kapalı.</p>}<button className="secondary" onClick={close}>Kapat</button></>
}

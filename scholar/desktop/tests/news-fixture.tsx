import {useState} from "react";
import {createRoot} from "react-dom/client";
import {NewsBell,NewsCenter,useNewsRead,type NewsItem} from "../src/NewsCenter";
import "../src/styles.css";
const items:NewsItem[]=[
 {event_key:"writing:9",category:"writing",title:"UYM-009 · Yazım başladı",body:"2/41 bölüm taslak",book_id:"UYM-009",created_at:"2026-12-09T13:00:00Z"},
 {event_key:"app:026",category:"application",title:"Scholar 0.2.6",body:"Yeni editör",book_id:null,created_at:"2026-12-09T12:00:00Z"},
 {event_key:"release:8",category:"publication",title:"UYM-008 · PDF yayında",body:"Geliştirme baskısı",book_id:"UYM-008",created_at:"2026-12-08T12:00:00Z"}
];
function App(){
 const [account,setAccount]=useState("test-a"),[center,setCenter]=useState(false),[online,setOnline]=useState(true),[book,setBook]=useState("");
 const read=useNewsRead(account);
 const props={items,read:read.read,mark:read.mark,online,openBook:setBook};
 return <div style={{padding:20}}><div className="toolbar" style={{justifyContent:"flex-end"}}><button onClick={()=>setAccount(a=>a==="test-a"?"test-b":"test-a")}>Hesap değiştir</button><button onClick={()=>setOnline(v=>!v)}>Bağlantı değiştir</button><NewsBell {...props} openCenter={()=>setCenter(true)}/></div><output id="book">{book}</output>{center&&<NewsCenter {...props}/>}</div>
}
createRoot(document.getElementById("root")!).render(<App/>);

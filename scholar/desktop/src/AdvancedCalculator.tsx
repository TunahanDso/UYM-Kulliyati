import {useState} from "react";
import {matrix,multiply,transpose,add,eliminate,inverse,complex,quadratic,units,convert,sample} from "./advancedCalc";
import type {Complex,Matrix} from "./advancedCalc";
const fmt=(n:number)=>Number(n.toPrecision(10)).toString();
const cn=(z:Complex)=>fmt(z.re)+(z.im<0?" − ":" + ")+fmt(Math.abs(z.im))+"i";
type Mode="matrix"|"complex"|"equation"|"units"|"graph";
export default function AdvancedCalculator({mode}:{mode:Mode}){
 const [a,setA]=useState("2 1\n1 3"),[b,setB]=useState("1 0\n0 1"),[matrixOp,setMatrixOp]=useState("mul");
 const [values,setValues]=useState(["1","2","3","4"]),[complexOp,setComplexOp]=useState("mul");
 const [coeff,setCoeff]=useState(["1","-3","2"]),[group,setGroup]=useState("Uzunluk"),[from,setFrom]=useState("m"),[to,setTo]=useState("mm"),[amount,setAmount]=useState("1");
 const [expr,setExpr]=useState("sin(x)"),[xmin,setXmin]=useState("-6.28"),[xmax,setXmax]=useState("6.28"),[degrees,setDegrees]=useState(false);
 const [error,setError]=useState(""),[output,setOutput]=useState<string|null>(null),[mat,setMat]=useState<Matrix|null>(null),[graph,setGraph]=useState<ReturnType<typeof sample>|null>(null);
 const num=(v:string)=>{if(!v.trim()||!Number.isFinite(Number(v)))throw Error("Geçerli bir sayı gir.");return Number(v)};
 const unitNames=(g:string)=>g==="Sıcaklık"?["°C","K","°F"]:Object.keys(units[g]);
 function compute(){setError("");setOutput(null);setMat(null);setGraph(null);try{
  if(mode==="matrix"){const x=matrix(a);if(matrixOp==="det")setOutput("det(A) = "+fmt(eliminate(x).det));else if(matrixOp==="inverse")setMat(inverse(x));else if(matrixOp==="transpose")setMat(transpose(x));else{const y=matrix(b);setMat(matrixOp==="mul"?multiply(x,y):matrixOp==="solve"?eliminate(x,y).solution!:add(x,y,matrixOp==="sub"?-1:1))}}
  else if(mode==="complex"){const [x,y,u,v]=values.map(num);const z=complex({re:x,im:y},{re:u,im:v},complexOp);setOutput(cn(z)+"\n|z| = "+fmt(Math.hypot(z.re,z.im))+"\narg(z) = "+(z.re===0&&z.im===0?"tanımsız":fmt(Math.atan2(z.im,z.re)*180/Math.PI)+"°"))}
  else if(mode==="equation"){const [x,y,z]=coeff.map(num);setOutput(quadratic(x,y,z).map((r,i)=>"x"+(i+1)+" = "+cn(r)).join("\n"))}
  else if(mode==="units")setOutput(fmt(convert(group,from,to,num(amount)))+" "+to);
  else setGraph(sample(expr,num(xmin),num(xmax),degrees));
 }catch(e){setError(e instanceof Error?e.message:"Hesaplama başarısız.")}}
 const numberInput=(label:string,val:string,change:(s:string)=>void)=><label className="advanced-field">{label}<input type="text" inputMode="decimal" value={val} onChange={e=>change(e.target.value)}/></label>;
 return <section className="settings-section advanced-calculator"><form onSubmit={e=>{e.preventDefault();compute()}}>
 {mode==="matrix"&&<><h2>Matris ve doğrusal sistem</h2><p>Satırları yeni satırla, elemanları boşlukla ayır. En fazla 8×8. AX=B çözümünde B sağ taraf matrisidir.</p><label className="advanced-field">İşlem<select value={matrixOp} onChange={e=>setMatrixOp(e.target.value)}>{[["mul","A × B"],["add","A + B"],["sub","A − B"],["transpose","Aᵀ"],["det","det(A)"],["inverse","A⁻¹"],["solve","AX = B"]].map(([id,t])=><option key={id} value={id}>{t}</option>)}</select></label><div className="advanced-fields"><label className="advanced-field">Matris A<textarea rows={5} value={a} onChange={e=>setA(e.target.value)}/></label>{["mul","add","sub","solve"].includes(matrixOp)&&<label className="advanced-field">Matris B<textarea rows={5} value={b} onChange={e=>setB(e.target.value)}/></label>}</div></>}
 {mode==="complex"&&<><h2>Kompleks sayılar</h2><p>Dikdörtgensel gösterim, genlik ve faz.</p><div className="advanced-fields">{values.map((v,i)=>numberInput(["Re(A)","Im(A)","Re(B)","Im(B)"][i],v,s=>setValues(old=>old.map((x,j)=>j===i?s:x))))}</div><label className="advanced-field">İşlem<select value={complexOp} onChange={e=>setComplexOp(e.target.value)}>{[["add","A + B"],["sub","A − B"],["mul","A × B"],["div","A / B"]].map(([id,t])=><option key={id} value={id}>{t}</option>)}</select></label></>}
 {mode==="equation"&&<><h2>Denklem çözücü</h2><p>ax² + bx + c = 0 · Gerçek veya kompleks kökler. a = 0 ise doğrusal çözüm.</p><div className="advanced-fields">{coeff.map((v,i)=>numberInput(["a","b","c"][i],v,s=>setCoeff(old=>old.map((x,j)=>j===i?s:x))))}</div></>}
 {mode==="units"&&<><h2>Birim dönüştürücü</h2><label className="advanced-field">Büyüklük<select value={group} onChange={e=>{const g=e.target.value;setGroup(g);const list=unitNames(g);setFrom(list[0]);setTo(list[1])}}>{[...Object.keys(units),"Sıcaklık"].map(g=><option key={g}>{g}</option>)}</select></label>{numberInput("Değer",amount,setAmount)}<div className="advanced-fields">{[[from,setFrom,"Kaynak"],[to,setTo,"Hedef"]].map(([v,set,label])=><label className="advanced-field" key={String(label)}>{String(label)}<select value={String(v)} onChange={e=>(set as (s:string)=>void)(e.target.value)}>{unitNames(group).map(u=><option key={u}>{u}</option>)}</select></label>)}</div></>}
 {mode==="graph"&&<><h2>Fonksiyon grafiği</h2><p>y=f(x). Örnek: sin(x), x^2-4, 1/x. Çarpma için * kullan.</p><label className="advanced-field">f(x)<input value={expr} onChange={e=>setExpr(e.target.value)} maxLength={480}/></label><div className="advanced-fields">{numberInput("x min",xmin,setXmin)}{numberInput("x max",xmax,setXmax)}<label className="advanced-field">Açı<select value={degrees?"deg":"rad"} onChange={e=>setDegrees(e.target.value==="deg")}><option value="rad">RAD</option><option value="deg">DEG</option></select></label></div></>}
 <button className="primary" type="submit">{mode==="graph"?"Grafiği çiz":"Hesapla"}</button></form>
 {error&&<div className="error" role="alert">{error}</div>}{output&&<pre className="advanced-result">{output}</pre>}{mat&&<div className="matrix-result"><table><tbody>{mat.map((r,i)=><tr key={i}>{r.map((v,j)=><td key={j}>{fmt(v)}</td>)}</tr>)}</tbody></table></div>}{graph&&<Plot data={graph}/>}
 </section>
}
function Plot({data}:{data:ReturnType<typeof sample>}){
 const vals=data.flatMap(p=>p.y===null?[]:[p.y]).sort((a,b)=>a-b),lo=vals[Math.floor((vals.length-1)*.02)],hi=vals[Math.ceil((vals.length-1)*.98)];const pad=hi===lo?Math.max(1,Math.abs(lo)*.1):(hi-lo)*.08;
 const ymin=lo-pad,ymax=hi+pad,xmin=data[0].x,xmax=data[data.length-1].x;
 if(!Number.isFinite(ymax-ymin)||ymax===ymin)return <p className="error">Grafik ölçeği sayısal sınır dışında.</p>;
 const px=(x:number)=>58+(x-xmin)/(xmax-xmin)*542,py=(y:number)=>18+(ymax-y)/(ymax-ymin)*246;
 let d="",prev=false;for(const p of data){if(p.y===null||p.y<ymin||p.y>ymax){prev=false;continue}d+=(prev?" L":" M")+px(p.x).toFixed(2)+" "+py(p.y).toFixed(2);prev=true}
 return <div className="graph-result"><svg viewBox="0 0 620 300" role="img" aria-label="Örneklenmiş fonksiyon grafiği">{Array.from({length:6},(_,i)=>{const x=xmin+(xmax-xmin)*i/5,y=ymin+(ymax-ymin)*i/5;return <g key={i}><path d={"M"+px(x)+" 18V264 M58 "+py(y)+"H600"} stroke="currentColor" opacity=".14"/><text x={px(x)} y="283" textAnchor="middle" fontSize="10" fill="currentColor">{fmt(x)}</text><text x="52" y={py(y)+4} textAnchor="end" fontSize="10" fill="currentColor">{fmt(y)}</text></g>})}{xmin<=0&&xmax>=0&&<path d={"M"+px(0)+" 18V264"} stroke="currentColor" opacity=".6"/>}{ymin<=0&&ymax>=0&&<path d={"M58 "+py(0)+"H600"} stroke="currentColor" opacity=".6"/>}<path d={d} stroke="var(--accent)" strokeWidth="2.2" fill="none"/></svg><p className="small">241 örnek; görünüm uç değerleri kırpar. Kesiklik ve kökler yaklaşık görselleştirmedir.</p></div>
}

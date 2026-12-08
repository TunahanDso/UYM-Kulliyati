import {calculate} from "./calculator.js";
export type Matrix=number[][];
const finite=(n:number)=>{if(!Number.isFinite(n))throw Error("Sayısal taşma veya tanımsız sonuç.");return n};
export function matrix(text:string):Matrix{
 if(text.length>3000)throw Error("Matris girdisi çok uzun.");
 const rows=text.trim().split(/[;\n]+/).map(s=>s.trim().split(/[\s,]+/).map(v=>{if(!/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i.test(v))throw Error("Geçersiz matris elemanı.");return finite(Number(v))}));
 if(!rows.length||rows.length>8||rows[0].length>8||rows.some(r=>r.length!==rows[0].length))throw Error("Matris 1–8 satır ve sütunlu, dikdörtgen olmalı.");
 return rows;
}
export function multiply(a:Matrix,b:Matrix):Matrix{if(a[0].length!==b.length)throw Error("A sütun sayısı B satır sayısına eşit olmalı.");return a.map(r=>b[0].map((_,j)=>finite(r.reduce((s,v,k)=>s+v*b[k][j],0))))}
export function transpose(a:Matrix):Matrix{return a[0].map((_,j)=>a.map(r=>r[j]))}
export function add(a:Matrix,b:Matrix,sign=1):Matrix{if(a.length!==b.length||a[0].length!==b[0].length)throw Error("Matris boyutları eşit olmalı.");return a.map((r,i)=>r.map((v,j)=>finite(v+sign*b[i][j])))}
export function eliminate(a:Matrix,b?:Matrix):{det:number;solution:Matrix|null}{
 const n=a.length;if(a[0].length!==n)throw Error("Kare matris gerekli.");
 if(b&&b.length!==n)throw Error("B satır sayısı A ile aynı olmalı.");
 const m=a.map((r,i)=>[...r,...(b?.[i]??[])]),scale=a.map(r=>Math.max(...r.map(Math.abs)));
 let det=1;
 for(let k=0;k<n;k++){
  let p=k;for(let i=k+1;i<n;i++)if(Math.abs(m[i][k])/(scale[i]||1)>Math.abs(m[p][k])/(scale[p]||1))p=i;
  if(scale[p]===0||Math.abs(m[p][k])/scale[p]<=1e-12){if(b)throw Error("Matris tekil veya kötü koşullu.");return {det:0,solution:null}}
  if(p!==k){[m[p],m[k]]=[m[k],m[p]];[scale[p],scale[k]]=[scale[k],scale[p]];det=-det}
  const pivot=m[k][k];det=finite(det*pivot);m[k]=m[k].map(x=>finite(x/pivot));
  for(let i=0;i<n;i++)if(i!==k){const f=m[i][k];m[i]=m[i].map((x,j)=>finite(x-f*m[k][j]))}
 }
 return {det,solution:b?m.map(r=>r.slice(n)):null};
}
export function inverse(a:Matrix){return eliminate(a,a.map((r,i)=>r.map((_,j)=>i===j?1:0))).solution!}
export type Complex={re:number;im:number};
export function complex(a:Complex,b:Complex,op:string):Complex{
 const {re:x,im:y}=a,{re:u,im:v}=b;
 let re:number,im:number;
 switch(op){
 case "add":re=x+u;im=y+v;break;
 case "sub":re=x-u;im=y-v;break;
 case "mul":re=x*u-y*v;im=x*v+y*u;break;
 case "div":{if(u===0&&v===0)throw Error("Sıfıra bölme.");const d=Math.max(Math.abs(u),Math.abs(v)),ur=u/d,vr=v/d,den=ur*ur+vr*vr;re=(x/d*ur+y/d*vr)/den;im=(y/d*ur-x/d*vr)/den;break}
 default:throw Error("Bilinmeyen işlem.");
 }return {re:finite(re),im:finite(im)};
}
export function quadratic(a:number,b:number,c:number):Complex[]{
 [a,b,c].forEach(finite);if(a===0){if(b===0)throw Error(c===0?"Sonsuz çözüm.":"Çözüm yok.");return [{re:finite(-c/b),im:0}]}
 const s=Math.max(Math.abs(a),Math.abs(b),Math.abs(c));a/=s;b/=s;c/=s;
 const d=b*b-4*a*c;
 if(d<0){const re=finite(-b/(2*a)),im=finite(Math.sqrt(-d)/(2*Math.abs(a)));return [{re,im},{re,im:-im}]}
 const q=-0.5*(b+(b>=0?1:-1)*Math.sqrt(d));
 if(q===0)return [{re:0,im:0},{re:0,im:0}];
 return [{re:finite(q/a),im:0},{re:finite(c/q),im:0}];
}
export const units:Record<string,Record<string,number>>={
 "Uzunluk":{"m":1,"mm":.001,"cm":.01,"km":1000,"in":.0254,"ft":.3048},
 "Kütle":{"kg":1,"g":.001,"lb":.45359237},
 "Kuvvet":{"N":1,"kN":1000,"lbf":4.4482216152605},
 "Basınç":{"Pa":1,"kPa":1000,"MPa":1e6,"bar":1e5,"psi":6894.757293168,"atm":101325},
 "Enerji":{"J":1,"kJ":1000,"Wh":3600,"kWh":3.6e6},
 "Güç":{"W":1,"kW":1000,"hp":745.699871582},
 "Hız":{"m/s":1,"km/h":1/3.6,"mph":.44704},
 "Açısal hız":{"rad/s":1,"rpm":2*Math.PI/60,"deg/s":Math.PI/180},
 "Tork":{"N·m":1,"N·mm":.001,"lbf·ft":1.3558179483314},
 "Zaman":{"s":1,"ms":.001,"µs":1e-6,"min":60,"h":3600},
 "Frekans":{"Hz":1,"kHz":1000,"MHz":1e6},
 "Açı":{"rad":1,"deg":Math.PI/180}
};
export function convert(group:string,from:string,to:string,value:number){
 if(group==="Sıcaklık"){const c=from==="°C"?value:from==="K"?value-273.15:(value-32)*5/9;if(c< -273.15-1e-10)throw Error("Mutlak sıfırın altı.");return finite(to==="°C"?c:to==="K"?c+273.15:c*9/5+32)}
 const g=units[group];if(!g||!Object.prototype.hasOwnProperty.call(g,from)||!Object.prototype.hasOwnProperty.call(g,to))throw Error("Geçersiz birim.");return finite(value*g[from]/g[to]);
}
export function sample(expression:string,min:number,max:number,degrees:boolean){
 if(!Number.isFinite(min)||!Number.isFinite(max)||min>=max||!Number.isFinite(max-min))throw Error("Geçerli artan x aralığı gir.");
 if(expression.length>480)throw Error("İfade çok uzun.");
 const pts:{x:number;y:number|null}[]=[];
 for(let i=0;i<=240;i++){const x=min+(max-min)*i/240;let y:number|null=null;try{y=calculate(expression,degrees,0,x)}catch{}pts.push({x,y})}
 if(!pts.some(p=>p.y!==null))throw Error("Aralıkta geçerli sonuç yok.");return pts;
}

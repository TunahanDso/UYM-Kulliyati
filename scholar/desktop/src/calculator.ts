// Bounded arithmetic parser. No eval, code execution, property access or implicit multiplication.
export function calculate(source:string,degrees:boolean,answer=0,x?:number):number{
 if(source.length>512)throw Error("İfade çok uzun.");
 const s=source.replaceAll("×","*").replaceAll("÷","/").replaceAll("−","-").replaceAll("π","pi").replaceAll(" ","").toLowerCase();
 const tokens=s.match(/(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?|[a-z]+|[()+\-*/^%,!]/g)??[];
 if(tokens.join("")!==s||!tokens.length||tokens.length>256)throw Error("Geçersiz ifade.");
 let i=0,depth=0;
 const take=(x:string)=>tokens[i]===x?(i++,true):false;
 const need=(x:string)=>{if(!take(x))throw Error("Beklenen: "+x)};
 const finite=(n:number)=>{if(!Number.isFinite(n))throw Error("Tanımsız veya taşan sonuç.");return n};
 const rad=(x:number)=>degrees?x*Math.PI/180:x,angle=(x:number)=>degrees?x*180/Math.PI:x;
 const funcs:Record<string,(x:number)=>number>={sin:x=>Math.sin(rad(x)),cos:x=>Math.cos(rad(x)),tan:x=>{if(Math.abs(Math.cos(rad(x)))<1e-14)throw Error("Tanımsız tanjant.");return Math.tan(rad(x))},asin:x=>angle(Math.asin(x)),acos:x=>angle(Math.acos(x)),atan:x=>angle(Math.atan(x)),sqrt:Math.sqrt,cbrt:Math.cbrt,ln:Math.log,log:Math.log10,exp:Math.exp,abs:Math.abs,sinh:Math.sinh,cosh:Math.cosh,tanh:Math.tanh,floor:Math.floor,ceil:Math.ceil,round:Math.round};
 function atom():number{if(++depth>48)throw Error("Çok fazla iç içe ifade.");try{
  if(take("(")){const n=sum();need(")");return n}
  const t=tokens[i++];if(!t)throw Error("Eksik ifade.");
  if(/^(?:\d|\.)/.test(t))return finite(Number(t));
  if(t==="pi")return Math.PI;if(t==="e")return Math.E;if(t==="ans")return answer;if(t==="x"&&x!==undefined)return finite(x);
  if(Object.prototype.hasOwnProperty.call(funcs,t)){need("(");const n=sum();need(")");return finite(funcs[t](n))}
  throw Error("Bilinmeyen işlev: "+t);
 }finally{depth--}}
 function postfix():number{let n=atom();while(take("!")){if(!Number.isInteger(n)||n<0||n>170)throw Error("Faktöriyel: 0–170 arası tamsayı.");let v=1;for(let k=2;k<=n;k++)v*=k;n=finite(v)}return n}
 function power():number{const a=postfix();return take("^")?finite(a**unary()):a}
 function unary():number{if(take("+"))return unary();if(take("-"))return -unary();return power()}
 function product():number{let n=unary();while(true){if(take("*"))n=finite(n*unary());else if(take("/"))n=finite(n/unary());else if(take("%"))n=finite(n%unary());else return n}}
 function sum():number{let n=product();while(true){if(take("+"))n=finite(n+product());else if(take("-"))n=finite(n-product());else return n}}
 const n=finite(sum());if(i!==tokens.length)throw Error("Beklenmeyen simge: "+tokens[i]);return n;
}
export function engineering(n:number){if(n===0)return "0";const power=Math.max(-321,Math.floor(Math.log10(Math.abs(n))/3)*3);return Number((n/10**power).toPrecision(12))+" × 10^"+power;}

import {authenticate,validate} from "./verify.ts";
const json=(status:number,body:unknown)=>new Response(JSON.stringify(body),{status,headers:{"content-type":"application/json","cache-control":"no-store"}});
async function body(req:Request){
 const max=131072;if(Number(req.headers.get("content-length")??0)>max)throw Error("Too large");
 const reader=req.body?.getReader();if(!reader)throw Error("Empty body");
 const parts:Uint8Array[]=[];let length=0;
 try{for(;;){const {done,value}=await reader.read();if(done)break;length+=value.length;if(length>max){await reader.cancel();throw Error("Too large")}parts.push(value)}}finally{reader.releaseLock()}
 const data=new Uint8Array(length);let pos=0;for(const p of parts){data.set(p,pos);pos+=p.length}
 return JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(data));
}
Deno.serve(async req=>{
 if(req.method!=="POST")return json(405,{error:"method_not_allowed"});
 let id;
 try{const auth=req.headers.get("authorization")??"";if(!auth.startsWith("Bearer "))throw Error("Missing token");id=await authenticate(auth.slice(7));}catch{return json(401,{error:"unauthorized_workflow"})}
 let args;
 try{args=validate(await body(req),id)}catch{return json(400,{error:"invalid_preview"})}
 const url=Deno.env.get("SUPABASE_URL"),key=Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
 if(!url||!key)return json(503,{error:"publisher_unconfigured"});
 try{
  const r=await fetch(url+"/rest/v1/rpc/scholar_ci_preview",{method:"POST",headers:{"apikey":key,"authorization":"Bearer "+key,"content-type":"application/json"},body:JSON.stringify(args),signal:AbortSignal.timeout(20000)});
  if(!r.ok)return json(409,{error:"publication_rejected"});
  const result=await r.json();
  if(!["active_preview","unchanged","final_preserved"].includes(result.state))return json(502,{error:"unexpected_receipt"});
  return json(200,result);
 }catch{return json(503,{error:"publication_unconfirmed"})}
});

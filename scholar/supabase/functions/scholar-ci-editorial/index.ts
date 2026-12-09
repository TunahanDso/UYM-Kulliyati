import { createRemoteJWKSet, jwtVerify } from "npm:jose@5.10.0";
const issuer="https://token.actions.githubusercontent.com";
const audience="urn:uym-scholar:editorial-sync:v1";
const repository="TunahanDso/UYM-Kulliyati";
const keys=createRemoteJWKSet(new URL(issuer+"/.well-known/jwks"),{timeoutDuration:5000,cooldownDuration:30000});
const reply=(status:number,body:unknown)=>new Response(JSON.stringify(body),{status,headers:{"content-type":"application/json","cache-control":"no-store"}});
const sha=/^[a-f0-9]{40}$/;
const bookId=/^UYM-(00[1-9]|0[1-4][0-9]|050)$/;
async function authenticate(token:string){
 if(token.length>16000)throw Error("token");
 const {payload:c}=await jwtVerify(token,keys,{issuer,audience,algorithms:["RS256"],requiredClaims:["iat","exp","nbf","jti","sub"],maxTokenAge:"5m",clockTolerance:10});
 // Custom GitHub subject templates are supported; authority comes from independently signed exact claims.
 if(c.repository!==repository||c.repository_id!=="1320501179"||c.ref!=="refs/heads/main"||c.ref_type!=="branch"||c.workflow_ref!==repository+"/.github/workflows/scholar-editorial-sync.yml@refs/heads/main"||c.runner_environment!=="github-hosted"||!["schedule","push","workflow_dispatch"].includes(String(c.event_name))||typeof c.sha!=="string"||!sha.test(c.sha)||c.workflow_sha!==c.sha||typeof c.sub!=="string"||!c.sub||typeof c.iat!=="number"||typeof c.exp!=="number"||c.exp-c.iat>600)throw Error("claims");
}
function object(x:unknown):Record<string,unknown>{if(!x||typeof x!=="object"||Array.isArray(x))throw Error("object");return x as Record<string,unknown>}
function exact(x:Record<string,unknown>,names:string[]){if(Object.keys(x).length!==names.length||!names.every(n=>Object.hasOwn(x,n)))throw Error("fields")}
function validText(x:unknown,max:number):x is string{return typeof x==="string"&&x.trim().length>0&&Array.from(x).length<=max}
function candidate(raw:unknown){
 const d=object(raw);exact(d,["book_id","title","source_commit","chapters"]);
 if(typeof d.book_id!=="string"||!bookId.test(d.book_id)||!validText(d.title,270)||typeof d.source_commit!=="string"||!sha.test(d.source_commit)||!Array.isArray(d.chapters)||d.chapters.length<1||d.chapters.length>100)throw Error("identity");
 let closed=false;
 for(const [i,raw] of d.chapters.entries()){
  const c=object(raw);exact(c,["number","title","status","included"]);
  if(c.number!==i+1||!validText(c.title,300)||!["draft","planned"].includes(String(c.status))||typeof c.included!=="boolean"||c.included&&(closed||c.status!=="draft"))throw Error("chapter");
  if(!c.included)closed=true;
 }
 if(new TextEncoder().encode(JSON.stringify(d.chapters)).length>64000)throw Error("size");
 return {book:d.book_id,title:d.title,source:d.source_commit,chapters:d.chapters};
}
async function jsonBody(req:Request){
 const limit=800000;if(Number(req.headers.get("content-length")??0)>limit)throw Error("size");
 const reader=req.body?.getReader();if(!reader)throw Error("body");const parts:Uint8Array[]=[];let length=0;
 try{for(;;){const {done,value}=await reader.read();if(done)break;length+=value.length;if(length>limit){await reader.cancel();throw Error("size")}parts.push(value)}}finally{reader.releaseLock()}
 const all=new Uint8Array(length);let at=0;for(const part of parts){all.set(part,at);at+=part.length}return JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(all));
}
Deno.serve(async req=>{
 if(req.method!=="POST")return reply(405,{error:"method"});
 try{const auth=req.headers.get("authorization")??"";if(!auth.startsWith("Bearer "))throw Error("auth");await authenticate(auth.slice(7))}catch{return reply(401,{error:"unauthorized_workflow"})}
 let raw;try{raw=object(await jsonBody(req))}catch{return reply(400,{error:"invalid_catalog"})}
 const url=Deno.env.get("SUPABASE_URL"),key=Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");if(!url||!key)return reply(503,{error:"unconfigured"});
 async function api(path:string,body?:unknown){const r=await fetch(url+"/rest/v1/"+path,{method:body===undefined?"GET":"POST",headers:{apikey:key!,authorization:"Bearer "+key!,"content-type":"application/json"},body:body===undefined?undefined:JSON.stringify(body),signal:AbortSignal.timeout(12000)});if(!r.ok)throw Error("database");return await r.json()}
 if(raw.kind==="plan"){
  try{
   exact(raw,["kind","source_commit","books"]);
   if(typeof raw.source_commit!=="string"||!sha.test(raw.source_commit)||!Array.isArray(raw.books)||raw.books.length<1||raw.books.length>999)throw Error("registry");
   const ids=new Set<string>(),slug=/^[a-z][a-z0-9-]{0,63}$/;
   for(const item of raw.books){const b=object(item);exact(b,["book_id","title","department","category"]);
    if(typeof b.book_id!=="string"||!/^UYM-(?!000)[0-9]{3}$/.test(b.book_id)||ids.has(b.book_id)||!validText(b.title,300)||[b.department,b.category].some(v=>v!==null&&(typeof v!=="string"||!slug.test(v))))throw Error("row");ids.add(b.book_id);
   }
  }catch{return reply(400,{error:"invalid_registry"})}
  try{const changed=await api("rpc/scholar_plan_sync",{p_source:raw.source_commit,p_books:raw.books});if(!Number.isInteger(changed))throw Error("receipt");return reply(200,{state:"plan_synced",changed})}catch{return reply(503,{error:"registry_unconfirmed"})}
 }
 let d;try{d=candidate(raw)}catch{return reply(400,{error:"invalid_catalog"})}
 try{
  const query="book_id=eq."+d.book;
  const active=await api("scholar_releases?select=version&active=eq.true&"+query);
  if(active.some((x:{version:string})=>!x.version.startsWith("0.")))return reply(200,{state:"final_preserved"});
  const rows=await api("scholar_editorial_catalog?select=source_commit&"+query);
  if(rows[0]?.source_commit===d.source)return reply(200,{state:"unchanged"});
  const ok=await api("rpc/scholar_editorial_set",{p_book:d.book,p_title:d.title,p_source:d.source,p_chapters:d.chapters,p_expected:rows[0]?.source_commit??null});
  if(ok!==true)return reply(409,{error:"concurrent_change"});
  const after=await api("scholar_editorial_catalog?select=source_commit&"+query);
  if(after[0]?.source_commit!==d.source)return reply(409,{error:"readback_mismatch"});
  return reply(200,{state:"synced"});
 }catch{return reply(503,{error:"catalog_unconfirmed"})}
});

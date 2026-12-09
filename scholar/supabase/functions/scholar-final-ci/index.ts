import {createRemoteJWKSet,jwtVerify} from "npm:jose@5.10.0";
const REPO="TunahanDso/UYM-Kulliyati",ISSUER="https://token.actions.githubusercontent.com",AUD="urn:uym-scholar:final-ci:v1";
const jwks=createRemoteJWKSet(new URL(ISSUER+"/.well-known/jwks"),{timeoutDuration:5000,cooldownDuration:30000});
const reply=(status:number,data:unknown)=>new Response(JSON.stringify(data),{status,headers:{"content-type":"application/json","cache-control":"no-store"}});
const book=/^UYM-(?!000)[0-9]{3}$/,sha=/^[a-f0-9]{40}$/,hash=/^[a-f0-9]{64}$/,num=/^[1-9][0-9]{0,19}$/;
function obj(v:unknown):Record<string,unknown>{if(!v||typeof v!=="object"||Array.isArray(v))throw Error("object");return v as Record<string,unknown>}
function exact(o:Record<string,unknown>,keys:string[]){if(Object.keys(o).length!==keys.length||!keys.every(k=>Object.hasOwn(o,k)))throw Error("fields")}
const match=(v:unknown,re:RegExp)=>typeof v==="string"&&re.test(v);
const int=(v:unknown,max:number)=>typeof v==="number"&&Number.isSafeInteger(v)&&v>=1&&v<=max;
Deno.serve(async req=>{
 if(req.method!=="POST")return reply(405,{error:"method"});
 try{
  const auth=req.headers.get("authorization")??"";if(!auth.startsWith("Bearer ")||auth.length>16000)throw Error("auth");
  const {payload:c}=await jwtVerify(auth.slice(7),jwks,{issuer:ISSUER,audience:AUD,algorithms:["RS256"],requiredClaims:["iat","exp","nbf","jti","sub"],maxTokenAge:"5m",clockTolerance:10});
  const checks={repository:c.repository===REPO&&c.repository_id==="1320501179",ref:c.ref==="refs/heads/main"&&c.ref_type==="branch",workflow:c.workflow_ref===REPO+"/.github/workflows/scholar-final-publish.yml@refs/heads/main",source:match(c.sha,sha)&&c.workflow_sha===c.sha,event:["schedule","push","workflow_dispatch","workflow_run"].includes(String(c.event_name)),runner:c.runner_environment==="github-hosted",lifetime:typeof c.iat==="number"&&typeof c.exp==="number"&&c.exp>c.iat&&c.exp-c.iat<=600};
  if(Object.values(checks).some(v=>!v)){console.warn("Final claims rejected",Object.keys(checks).filter(k=>!checks[k as keyof typeof checks]).join(","));throw Error("claims")}
 }catch{return reply(401,{error:"unauthorized_workflow"})}
 let d;try{
  if(Number(req.headers.get("content-length")??0)>8192)throw Error("size");const reader=req.body?.getReader();if(!reader)throw Error("body");const chunks:Uint8Array[]=[];let n=0;
  try{for(;;){const {done,value}=await reader.read();if(done)break;n+=value.length;if(n>8192){await reader.cancel();throw Error("size")}chunks.push(value)}}finally{reader.releaseLock()}
  const bytes=new Uint8Array(n);let offset=0;for(const c of chunks){bytes.set(c,offset);offset+=c.length}
  d=obj(JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(bytes)));
 }catch{return reply(400,{error:"body"})}
 const url=Deno.env.get("SUPABASE_URL"),key=Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");if(!url||!key)return reply(503,{error:"config"});
 async function api(path:string,data?:unknown){const res=await fetch(url+"/rest/v1/"+path,{method:data===undefined?"GET":"POST",headers:{apikey:key!,authorization:"Bearer "+key!,"content-type":"application/json"},body:data===undefined?undefined:JSON.stringify(data),signal:AbortSignal.timeout(20000)});if(!res.ok)throw Error("database");return res.json()}
 if(d.action==="state"){
  try{exact(d,["action","book"]);if(!match(d.book,book))throw Error("book")}catch{return reply(400,{error:"book"})}
  try{const filter="book_id=eq."+d.book;const [catalog,releases]=await Promise.all([api("scholar_editorial_catalog?select=book_id,title,source_commit,chapters&"+filter),api("scholar_releases?select=book_id,version,source_commit,sha256&active=eq.true&"+filter)]);return reply(200,{catalog,releases})}catch{return reply(503,{error:"state"})}
 }
 if(d.action==="activate"){
  let p;try{exact(d,["action","receipt"]);p=obj(d.receipt);exact(p,["p_book","p_source","p_sha","p_bytes","p_pages","p_run","p_artifact","p_digest"]);if(!match(p.p_book,book)||!match(p.p_source,sha)||!match(p.p_sha,hash)||!int(p.p_bytes,33554432)||!int(p.p_pages,100000)||!match(p.p_run,num)||!match(p.p_artifact,num)||!match(p.p_digest,/^sha256:[a-f0-9]{64}$/))throw Error("receipt")}catch{return reply(400,{error:"receipt"})}
  try{const result=await api("rpc/scholar_ci_final",p);if(!["active_final","final_preserved","source_advanced"].includes(result.state))throw Error("result");return reply(200,result)}catch{return reply(409,{error:"activation_rejected"})}
 }
 return reply(400,{error:"action"});
});

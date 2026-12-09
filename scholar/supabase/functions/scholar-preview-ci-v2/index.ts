import {createRemoteJWKSet,jwtVerify} from "npm:jose@5.10.0";
const REPO="TunahanDso/UYM-Kulliyati",PINS=new Set(["7aff108467fa18485443db23d2a93658755c02ee","a074e033fddba2dce8f44bf54c9d8987154ecd9f","f5294641b9a36d65a53a66281baa48e53fbc69bf"]),ISSUER="https://token.actions.githubusercontent.com",AUD="urn:uym-scholar:preview-ci:v2";
const remote=createRemoteJWKSet(new URL(ISSUER+"/.well-known/jwks"),{timeoutDuration:5000,cooldownDuration:30000});
const reply=(status:number,body:unknown)=>new Response(JSON.stringify(body),{status,headers:{"content-type":"application/json","cache-control":"no-store"}});
const BOOK=/^UYM-(?!000)[0-9]{3}$/,SHA=/^[a-f0-9]{40}$/,HASH=/^[a-f0-9]{64}$/,RUN=/^[1-9][0-9]{0,19}$/;
function object(v:unknown):Record<string,unknown>{if(!v||typeof v!=="object"||Array.isArray(v))throw Error("object");return v as Record<string,unknown>}
function exact(o:Record<string,unknown>,keys:string[]){if(Object.keys(o).length!==keys.length||!keys.every(k=>Object.hasOwn(o,k)))throw Error("fields")}
const integer=(v:unknown,min:number,max:number)=>typeof v==="number"&&Number.isSafeInteger(v)&&v>=min&&v<=max;
async function authorize(token:string){
 if(token.length>16000)throw Error("token");
 const {payload:c}=await jwtVerify(token,remote,{issuer:ISSUER,audience:AUD,algorithms:["RS256"],requiredClaims:["iat","exp","nbf","jti","sub"],maxTokenAge:"5m",clockTolerance:10});
 const paths=["scholar-universal-build.yml","scholar-universal-build-batch.yml"];
 const pin=typeof c.job_workflow_sha==="string"&&PINS.has(c.job_workflow_sha)?c.job_workflow_sha:null;
 const job=pin?paths.find(p=>c.job_workflow_ref===REPO+"/.github/workflows/"+p+"@"+pin):undefined;
 const checks={repository:c.repository===REPO&&c.repository_id==="1320501179",main:c.ref==="refs/heads/main"&&c.ref_type==="branch",caller:c.workflow_ref===REPO+"/.github/workflows/scholar-auto-publish.yml@refs/heads/main",source:typeof c.sha==="string"&&SHA.test(c.sha)&&c.workflow_sha===c.sha,event:["schedule","push","workflow_dispatch","workflow_run"].includes(String(c.event_name)),runner:c.runner_environment==="github-hosted",pin:!!job&&!!pin,run:typeof c.run_id==="string"&&RUN.test(c.run_id),lifetime:typeof c.iat==="number"&&typeof c.exp==="number"&&c.exp>c.iat&&c.exp-c.iat<=600};
 if(Object.values(checks).some(v=>!v)){console.warn("Claim checks failed",Object.keys(checks).filter(k=>!checks[k as keyof typeof checks]).join(","));throw Error("claims")}
 return {job,run:String(c.run_id)};
}
async function body(req:Request){
 const max=100000;if(Number(req.headers.get("content-length")??0)>max)throw Error("size");
 const reader=req.body?.getReader();if(!reader)throw Error("body");const parts:Uint8Array[]=[];let length=0;
 try{for(;;){const {done,value}=await reader.read();if(done)break;length+=value.length;if(length>max){await reader.cancel();throw Error("size")}parts.push(value)}}finally{reader.releaseLock()}
 const all=new Uint8Array(length);let at=0;for(const p of parts){all.set(p,at);at+=p.length}return object(JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(all)));
}
Deno.serve(async req=>{
 if(req.method!=="POST")return reply(405,{error:"method"});
 let id;try{const auth=req.headers.get("authorization")??"";if(!auth.startsWith("Bearer "))throw Error("auth");id=await authorize(auth.slice(7))}catch{return reply(401,{error:"unauthorized_workflow"})}
 let d;try{d=await body(req)}catch{return reply(400,{error:"invalid_body"})}
 const url=Deno.env.get("SUPABASE_URL"),key=Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");if(!url||!key)return reply(503,{error:"unconfigured"});
 async function api(path:string,data?:unknown){const res=await fetch(url+"/rest/v1/"+path,{method:data===undefined?"GET":"POST",headers:{apikey:key!,authorization:"Bearer "+key!,"content-type":"application/json"},body:data===undefined?undefined:JSON.stringify(data),signal:AbortSignal.timeout(20000)});if(!res.ok)throw Error("database");return await res.json()}
 if(d.action==="state"){
  try{exact(d,["action","books"]);if(!Array.isArray(d.books)||d.books.length<1||d.books.length>50||new Set(d.books).size!==d.books.length||d.books.some(x=>typeof x!=="string"||!BOOK.test(x)))throw Error("books")}catch{return reply(400,{error:"invalid_books"})}
  try{const filter="book_id=in.("+d.books.join(",")+")";
   const [catalog,releases]=await Promise.all([api("scholar_editorial_catalog?select=book_id,source_commit,preview_version,preview_source_commit,chapters&"+filter),api("scholar_releases?select=book_id,version,source_commit&active=eq.true&"+filter)]);
   return reply(200,{state:"snapshot",catalog,releases});
  }catch{return reply(503,{error:"snapshot_unconfirmed"})}
 }
 if(d.action==="activate"){
  if(id.job!=="scholar-universal-build-batch.yml")return reply(403,{error:"wrong_job"});
  let p;try{
   exact(d,["action","preview"]);p=object(d.preview);exact(p,["p_book","p_title","p_source","p_version","p_sha","p_bytes","p_pages","p_chapters","p_expected_source","p_expected_version"]);
   if(typeof p.p_book!=="string"||!BOOK.test(p.p_book)||typeof p.p_title!=="string"||!p.p_title.trim()||p.p_title.length>270||typeof p.p_source!=="string"||!SHA.test(p.p_source)||p.p_version!=="0.1."+id.run||typeof p.p_sha!=="string"||!HASH.test(p.p_sha)||!integer(p.p_bytes,1,33554432)||!integer(p.p_pages,1,100000)||!Array.isArray(p.p_chapters)||p.p_chapters.length<1||p.p_chapters.length>100)throw Error("identity");
   if(typeof p.p_expected_source!=="string"||!SHA.test(p.p_expected_source)||p.p_expected_version!==null&&(typeof p.p_expected_version!=="string"||!/^0[.][0-9]+[.][0-9]+$/.test(p.p_expected_version)))throw Error("expected state");
   let included=0,closed=false;
   for(const [i,item] of p.p_chapters.entries()){const ch=object(item);exact(ch,["number","title","status","included"]);if(ch.number!==i+1||typeof ch.title!=="string"||!ch.title.trim()||ch.title.length>300||!["draft","planned"].includes(String(ch.status))||typeof ch.included!=="boolean"||ch.included&&(closed||ch.status!=="draft"))throw Error("chapter");if(ch.included)included++;else closed=true}
   if(included*5<p.p_chapters.length||Number(p.p_pages)<included)throw Error("threshold");
  }catch{return reply(400,{error:"invalid_preview"})}
  try{const result=await api("rpc/scholar_ci_preview_snapshot",p);if(!["active_preview","unchanged","final_preserved","source_advanced","active_changed"].includes(result.state))throw Error("receipt");return reply(200,result)}catch{return reply(409,{error:"activation_rejected"})}
 }
 return reply(400,{error:"unknown_action"});
});

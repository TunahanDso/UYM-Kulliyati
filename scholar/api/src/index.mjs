const BOOK = /^UYM-(?:00[1-9]|0[1-4][0-9]|050)$/;
const VERSION = /^(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)$/;
const SHA = /^[a-f0-9]{64}$/;
const BASE = "https://mdknugxofamcvjbxyhcy.supabase.co";

function headers(extra = {}) {
  return new Headers({"Cache-Control":"private, no-store", "X-Content-Type-Options":"nosniff", ...extra});
}
function json(status, data, extra = {}) {
  return new Response(JSON.stringify(data), {status, headers: headers({"Content-Type":"application/json; charset=utf-8", ...extra})});
}
class HttpError extends Error {
  constructor(status, code) { super(code); this.status = status; }
}
async function upstream(env, bearer, path, method="GET", transport=(input,init)=>globalThis.fetch(input,init)) {
  const r = await transport(BASE + path, {
    method, redirect:"manual", headers:{
      apikey:env.SUPABASE_PUBLISHABLE_KEY, Authorization:bearer, "Content-Type":"application/json"
    }, ...(method==="POST"?{body:"{}"}:{}), signal:AbortSignal.timeout(8000)
  });
  if (r.status===401) throw new HttpError(401,"unauthenticated");
  if (r.status===403) throw new HttpError(403,"forbidden");
  if (!r.ok) throw new HttpError(503,"identity_service_unavailable");
  return r.json();
}
// Single inclusive byte range; malformed and unsatisfiable ranges fail closed.
export function parseRange(value, size) {
  if (value===null) return null;
  const m = /^bytes=(\d*)-(\d*)$/.exec(value);
  if (!m || (!m[1]&&!m[2])) return false;
  const a=m[1]?Number(m[1]):null, b=m[2]?Number(m[2]):null;
  if ((a!==null&&!Number.isSafeInteger(a))||(b!==null&&!Number.isSafeInteger(b))) return false;
  if (a===null) {
    if (b===0) return false;
    const length=Math.min(size,b);
    return {offset:size-length,length};
  }
  if (a>=size||(b!==null&&b<a)) return false;
  return {offset:a,length:(b===null?size-1:Math.min(b,size-1))-a+1};
}
export function releaseKey(row, id) {
  if (!row || row.book_id!==id || !VERSION.test(row.version)||row.version.length>64||
      !SHA.test(row.sha256)||!Number.isSafeInteger(row.bytes)||row.bytes<1||row.active!==true) {
    throw new HttpError(503,"invalid_release");
  }
  const key="books/"+id+"/"+row.version+"/"+row.sha256+".pdf";
  if (row.object_key!==key) throw new HttpError(503,"invalid_release");
  return key;
}
const PACKAGE_SHA=/^[a-f0-9]{64}$/;
const PACKAGE_MEDIA=new Set(["application/json","application/pdf","application/octet-stream","text/plain","text/csv","image/png","image/jpeg","image/webp","image/svg+xml","model/gltf-binary","audio/mpeg","audio/ogg","audio/mp4","audio/wav"]);
export function validLivingManifest(m,row){
 if(!m||Object.prototype.hasOwnProperty.call(m,"qa_only")||m.schema_version!==1||m.book_id!==row.book_id||m.version!==row.version||m.source_commit!==row.source_commit||m.pdf_sha256!==row.sha256||!Number.isSafeInteger(m.pages)||m.pages<1||!Array.isArray(m.elements)||!Array.isArray(m.assets)||m.assets.length>10000||m.elements.length>20000)return false;
 const assets=new Map(),ids=new Set();
 for(const a of m.assets){
  if(!a||typeof a.id!=="string"||ids.has(a.id)||!PACKAGE_SHA.test(a.sha256)||!Number.isSafeInteger(a.bytes)||a.bytes<1||a.bytes>33554432||!PACKAGE_MEDIA.has(a.media_type)||!["figure","graph","experiment","data","model","audio","content"].includes(a.role)||typeof a.name!=="string"||a.name.length>300)return false;
  ids.add(a.id);const previous=assets.get(a.sha256);if(previous&&(previous.bytes!==a.bytes||previous.media_type!==a.media_type))return false;assets.set(a.sha256,a);
 }
 const seen=new Set();
 for(const e of m.elements){
  if(!e||typeof e.id!=="string"||seen.has(e.id)||!["formula","figure","graph","box"].includes(e.kind)||!Number.isSafeInteger(e.page)||e.page<1||e.page>m.pages||typeof e.title!=="string"||e.title.length<1||e.title.length>200||typeof e.description!=="string"||e.description.length>500||!Array.isArray(e.rect)||e.rect.length!==4||!e.rect.every(Number.isFinite))return false;
  if(!e.source||typeof e.source.file!=="string"||e.source.file.length>300||!Number.isSafeInteger(e.source.start)||!Number.isSafeInteger(e.source.end)||e.source.start<1||e.source.end<e.source.start||!PACKAGE_SHA.test(e.source.sha256??""))return false;
  const [x,y,w,h]=e.rect;if(x<0||y<0||w<=0||h<=0||x+w>1.00000001||y+h>1.00000001)return false;
  if(e.kind==="formula"){if(typeof e.latex!=="string"||!e.latex.trim()||e.latex.length>16000)return false;}
  else if(!["image/png","image/jpeg","image/webp"].includes(assets.get(e.asset_sha256)?.media_type))return false;
  seen.add(e.id);
 }
 if(m.reading_pages!==undefined){
  if(!Array.isArray(m.reading_pages)||m.reading_pages.length>m.pages)return false;
  const byId=new Map(m.elements.map(e=>[e.id,e])),pageSet=new Set();
  for(const p of m.reading_pages){
   if(!p||p.coverage!=="complete_reviewed"||!Number.isSafeInteger(p.page)||p.page<1||p.page>m.pages||pageSet.has(p.page)||!Array.isArray(p.blocks)||p.blocks.length<1||p.blocks.length>150)return false;
   pageSet.add(p.page);const used=new Set();let total=0;
   for(const b of p.blocks){
    if(!b)return false;
    if(b.kind==="material"){
     if(used.has(b.element_id)||byId.get(b.element_id)?.page!==p.page)return false;used.add(b.element_id);
    }else{
     if(!["paragraph","heading","code"].includes(b.kind)||typeof b.text!=="string"||!b.text.trim()||b.text.length>16000||!b.source||typeof b.source.file!=="string"||b.source.file.length>300||!Number.isSafeInteger(b.source.start)||!Number.isSafeInteger(b.source.end)||b.source.start<1||b.source.end<b.source.start||!PACKAGE_SHA.test(b.source.sha256??""))return false;
     total+=b.text.length;if(total>100000)return false;
    }
   }
   if(m.elements.some(e=>e.page===p.page&&!used.has(e.id)))return false;
  }
 }
 return true;
}
async function sha256Hex(bytes){return [...new Uint8Array(await crypto.subtle.digest("SHA-256",bytes))].map(x=>x.toString(16).padStart(2,"0")).join("")}
async function livingPackage(env,row,release,asset){
 if(release!==row.sha256)return json(409,{error:"release_changed"});
 const prefix="books/"+row.book_id+"/living/"+release+"/v1/";
 const pointer=await env.BOOKS.get(prefix+"current.json");
 if(!pointer)return json(404,{error:"living_package_not_found"});
 if(!pointer.body||pointer.size<1||pointer.size>2048||!PACKAGE_SHA.test(pointer.customMetadata?.sha256??""))throw new HttpError(503,"invalid_living_pointer");
 const pointerBytes=await pointer.arrayBuffer();
 if(pointerBytes.byteLength!==pointer.size||await sha256Hex(pointerBytes)!==pointer.customMetadata.sha256)throw new HttpError(503,"invalid_living_pointer");
 const selected=JSON.parse(new TextDecoder().decode(pointerBytes));
 if(selected.schema_version!==1||!PACKAGE_SHA.test(selected.manifest_sha256??""))throw new HttpError(503,"invalid_living_pointer");
 const object=await env.BOOKS.get(prefix+"manifests/"+selected.manifest_sha256+".json");
 if(!object)throw new HttpError(503,"invalid_living_package");
 if(!object.body||object.size<1||object.size>2097152||!PACKAGE_SHA.test(object.customMetadata?.sha256??""))throw new HttpError(503,"invalid_living_package");
 const bytes=await object.arrayBuffer();
 if(bytes.byteLength!==object.size||object.customMetadata.sha256!==selected.manifest_sha256||await sha256Hex(bytes)!==selected.manifest_sha256)throw new HttpError(503,"invalid_living_package");
 const m=JSON.parse(new TextDecoder().decode(bytes));
 if(!validLivingManifest(m,row))throw new HttpError(503,"invalid_living_package");
 if(!asset)return new Response(bytes,{status:200,headers:headers({"Content-Type":"application/json; charset=utf-8","Content-Length":String(bytes.byteLength),"X-Scholar-Release":release,"X-Scholar-Sha256":object.customMetadata.sha256})});
 const a=m.assets.find(x=>x.sha256===asset);
 if(!a)return json(404,{error:"asset_not_found"});
 const b=await env.BOOKS.get(prefix+"blobs/"+asset);
 if(!b?.body||b.size!==a.bytes||b.customMetadata?.sha256!==asset)throw new HttpError(503,"asset_unavailable");
 // Arbitrary HTML/SVG/code is never rendered inline by this endpoint.
 return new Response(b.body,{status:200,headers:headers({"Content-Type":a.media_type,"Content-Length":String(a.bytes),"Content-Disposition":"attachment","Content-Security-Policy":"default-src 'none'; sandbox","X-Scholar-Release":release,"X-Scholar-Sha256":asset})});
}

export async function handle(request,env,transport=(input,init)=>globalThis.fetch(input,init)) {
  const url = new URL(request.url);
  if (url.pathname==="/health"&&request.method==="GET") return json(200,{status:"ok",service:"uym-scholar",environment:"staging"});
  if (url.pathname==="/ready"&&request.method==="GET") {
    const checks={r2:"not_checked",supabase:"not_checked"};
    if (!env.BOOKS || typeof env.BOOKS.head!=="function") checks.r2="binding_missing";
    else {
      try { await env.BOOKS.head("_health/readiness-probe"); checks.r2="ok"; }
      catch { checks.r2="probe_failed"; }
    }
    if (typeof env.SUPABASE_PUBLISHABLE_KEY!=="string" ||
        !/^sb_publishable_[A-Za-z0-9_-]+$/.test(env.SUPABASE_PUBLISHABLE_KEY))
      checks.supabase="key_missing_or_invalid_format";
    else {
      try {
        const r=await transport(BASE+"/auth/v1/settings",{headers:{apikey:env.SUPABASE_PUBLISHABLE_KEY},redirect:"manual",signal:AbortSignal.timeout(5000)});
        checks.supabase=r.ok?"ok":"http_"+r.status;
        if(r.body) await r.body.cancel();
      } catch { checks.supabase="probe_failed"; }
    }
    if(checks.r2!=="ok"||checks.supabase!=="ok")
      return json(503,{status:"not_ready",checks});
    return json(200,{status:"ready",environment:"staging"});
  }
  const match=/^\/v1\/books\/(UYM-\d{3})\/pdf$/.exec(url.pathname);
  const pack=/^\/v1\/books\/(UYM-\d{3})\/living\/([a-f0-9]{64})(?:\/assets\/([a-f0-9]{64}))?$/.exec(url.pathname);
  const catalog=url.pathname==="/v1/books";
  if (!catalog && (!(match||pack)||!BOOK.test((match||pack)[1]))) return json(404,{error:"not_found"});
  if (request.method!=="GET"&&!(match&&request.method==="HEAD")) return json(405,{error:"method_not_allowed"},{Allow:catalog?"GET":"GET, HEAD"});
  const bearer=request.headers.get("Authorization");
  if (!bearer || !/^Bearer [A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/.test(bearer)||bearer.length>8192)
    return json(401,{error:"unauthenticated"},{"WWW-Authenticate":"Bearer"});
  if (!env.SUPABASE_PUBLISHABLE_KEY?.startsWith("sb_publishable_")) return json(503,{error:"service_not_configured"});
  try {
    const auth=await upstream(env,bearer,"/auth/v1/user","GET",transport);
    if (!auth.id) throw new HttpError(401,"unauthenticated");
    const verified=await upstream(env,bearer,"/rest/v1/rpc/scholar_verified_student","POST",transport);
    if (verified!==true) throw new HttpError(403,"student_verification_required");
    if (catalog) {
      const rows=await upstream(env,bearer,"/rest/v1/scholar_books?select=book_id,title&visible=eq.true&order=book_id.asc","GET",transport);
      if (!Array.isArray(rows)) throw new HttpError(503,"catalog_unavailable");
      return json(200,{books:rows.map(({book_id,title})=>({book_id,title}))});
    }
    const allowed=await upstream(env,bearer,"/rest/v1/rpc/scholar_has_library_access","POST",transport);
    if (allowed!==true) throw new HttpError(403,"membership_required");
    const id=(match||pack)[1];
    const rows=await upstream(env,bearer,"/rest/v1/scholar_releases?select=book_id,version,sha256,bytes,object_key,active"+(pack?",source_commit":"")+"&book_id=eq."+id+"&active=eq.true&limit=2","GET",transport);
    if (!Array.isArray(rows)) throw new HttpError(503,"invalid_release");
    if (!rows.length) throw new HttpError(404,"release_not_found");
    if (rows.length!==1) throw new HttpError(503,"invalid_release");
    const row=rows[0], key=releaseKey(row,id);
    if(pack)return await livingPackage(env,row,pack[2],pack[3]);
    const meta=await env.BOOKS.head(key);
    if (!meta || meta.size!==row.bytes || meta.customMetadata?.sha256!==row.sha256)
      throw new HttpError(503,"artifact_unavailable");
    const h=headers({"Content-Type":"application/pdf","Accept-Ranges":"bytes","Content-Disposition":'inline; filename="'+id+'-'+row.version+'.pdf"',"ETag":meta.httpEtag,"X-Scholar-Release":row.version});
    if (request.method==="HEAD") {h.set("Content-Length",String(row.bytes));return new Response(null,{status:200,headers:h});}
    const ifRange=request.headers.get("If-Range");
    const range=parseRange(ifRange && ifRange!==meta.httpEtag?null:request.headers.get("Range"),row.bytes);
    if (range===false) return new Response(null,{status:416,headers:headers({"Content-Range":"bytes */"+row.bytes,"Accept-Ranges":"bytes"})});
    const object=await env.BOOKS.get(key,{...(range?{range}:{}),onlyIf:{etagMatches:meta.etag}});
    if (!object?.body||object.size!==row.bytes) throw new HttpError(503,"artifact_unavailable");
    if (range) {
      h.set("Content-Range","bytes "+range.offset+"-"+(range.offset+range.length-1)+"/"+row.bytes);
      h.set("Content-Length",String(range.length));
    } else h.set("Content-Length",String(row.bytes));
    return new Response(object.body,{status:range?206:200,headers:h});
  } catch (error) {
    return json(error instanceof HttpError?error.status:503,{error:error instanceof HttpError?error.message:"service_unavailable"});
  }
}
export default {fetch(request,env){return handle(request,env);}};

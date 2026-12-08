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
  const catalog=url.pathname==="/v1/books";
  if (!catalog && (!match||!BOOK.test(match[1]))) return json(404,{error:"not_found"});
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
    const id=match[1];
    const rows=await upstream(env,bearer,"/rest/v1/scholar_releases?select=book_id,version,sha256,bytes,object_key,active&book_id=eq."+id+"&active=eq.true&limit=2","GET",transport);
    if (!Array.isArray(rows)) throw new HttpError(503,"invalid_release");
    if (!rows.length) throw new HttpError(404,"release_not_found");
    if (rows.length!==1) throw new HttpError(503,"invalid_release");
    const row=rows[0], key=releaseKey(row,id);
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

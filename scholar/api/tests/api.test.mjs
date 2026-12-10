import {test} from "node:test";
import assert from "node:assert/strict";
import {handle,parseRange} from "../src/index.mjs";

const id="UYM-003", sha="a".repeat(64), key="books/"+id+"/1.0.0/"+sha+".pdf";
const row={book_id:id,version:"1.0.0",sha256:sha,bytes:10,object_key:key,active:true};
function fixture({verified=true,allowed=true,auth=200,releases=[row],broken=false,upstreamFailure=false}={}) {
  const calls=[];
  const data=new TextEncoder().encode("0123456789");
  const env={SUPABASE_PUBLISHABLE_KEY:"sb_publishable_test",BOOKS:{
    async head(k){calls.push("head");assert.equal(k,key);return {size:broken?9:10,etag:"e",httpEtag:'"e"',customMetadata:{sha256:sha}};},
    async get(k,opts){calls.push("get");assert.equal(k,key);assert.equal(opts.onlyIf.etagMatches,"e");const r=opts.range;return {size:10,body:r?data.slice(r.offset,r.offset+r.length):data};}
  }};
  const transport=async (url,opts)=>{
    assert.equal(opts.headers.Authorization,"Bearer a.b.c");
    assert.equal(opts.redirect,"manual");
    assert.equal(opts.headers.apikey,"sb_publishable_test");
    if(upstreamFailure) return new Response("{}",{status:500});
    if(url.endsWith("/auth/v1/user"))return Response.json({id:"test"},{status:auth});
    if(url.endsWith("scholar_verified_student"))return Response.json(verified);
    if(url.endsWith("scholar_has_library_access"))return Response.json(allowed);
    if(url.includes("scholar_releases?"))return Response.json(releases);
    if(url.includes("scholar_books?"))return Response.json([{book_id:id,title:"Book"}]);
    throw Error("unexpected upstream");
  };
  return {env,transport,calls};
}
async function get(f,headers={},path="/v1/books/UYM-003/pdf",method="GET"){
  return handle(new Request("https://test.invalid"+path,{method,headers:{Authorization:"Bearer a.b.c",...headers}}),f.env,f.transport);
}
test("invalid bearer rejected before storage",async()=>{const f=fixture();assert.equal((await get(f,{Authorization:""})).status,401);assert.deepEqual(f.calls,[]);});
test("invalid token rejected",async()=>{const f=fixture({auth:401});assert.equal((await get(f)).status,401);assert.deepEqual(f.calls,[]);});
test("unverified student rejected",async()=>{const f=fixture({verified:false});assert.equal((await get(f)).status,403);assert.deepEqual(f.calls,[]);});
test("no membership rejected before storage",async()=>{const f=fixture({allowed:false});assert.equal((await get(f)).status,403);assert.deepEqual(f.calls,[]);});
test("catalog accessible to verified student without membership",async()=>{const f=fixture({allowed:false});const r=await get(f,{},"/v1/books");assert.equal(r.status,200);assert.deepEqual(await r.json(),{books:[{book_id:id,title:"Book"}]});});
test("full PDF stream private",async()=>{const f=fixture();const r=await get(f);assert.equal(r.status,200);assert.equal(await r.text(),"0123456789");assert.equal(r.headers.get("cache-control"),"private, no-store");});
test("range stream",async()=>{const r=await get(fixture(),{Range:"bytes=2-4"});assert.equal(r.status,206);assert.equal(r.headers.get("content-range"),"bytes 2-4/10");assert.equal(await r.text(),"234");});
test("range variants",()=>{assert.deepEqual(parseRange("bytes=-3",10),{offset:7,length:3});assert.deepEqual(parseRange("bytes=8-",10),{offset:8,length:2});assert.equal(parseRange("bytes=10-",10),false);assert.equal(parseRange("bytes=0-1,3-4",10),false);});
test("invalid range 416",async()=>{const r=await get(fixture(),{Range:"bytes=99-"});assert.equal(r.status,416);assert.equal(r.headers.get("content-range"),"bytes */10");});
test("HEAD does not read body",async()=>{const f=fixture();const r=await get(f,{},undefined,"HEAD");assert.equal(r.status,200);assert.equal(r.headers.get("content-length"),"10");assert.deepEqual(f.calls,["head"]);});
test("arbitrary key blocked",async()=>{const f=fixture({releases:[{...row,object_key:"other/private.pdf"}]});assert.equal((await get(f)).status,503);assert.deepEqual(f.calls,[]);});
test("missing release and bad metadata fail closed",async()=>{assert.equal((await get(fixture({releases:[]}))).status,404);assert.equal((await get(fixture({broken:true}))).status,503);});
test("identity outage fails closed",async()=>{const f=fixture({upstreamFailure:true});assert.equal((await get(f)).status,503);assert.deepEqual(f.calls,[]);});
test("no arbitrary route or write access",async()=>{const f=fixture();assert.equal((await get(f,{},"/v1/books/UYM-999/pdf")).status,404);assert.equal((await get(f,{},undefined,"POST")).status,405);assert.deepEqual(f.calls,[]);});

test("readiness checks actual bindings without exposing metadata",async()=>{
  const env={SUPABASE_PUBLISHABLE_KEY:"sb_publishable_test",BOOKS:{async head(k){assert.equal(k,"_health/readiness-probe");return null;}}};
  const req=new Request("https://test.invalid/ready");
  const transport=async(url,opts)=>{assert.ok(url.endsWith("/auth/v1/settings"));assert.equal(opts.headers.apikey,env.SUPABASE_PUBLISHABLE_KEY);assert.equal(opts.redirect,"manual");return Response.json({});};
  const r=await handle(req,env,transport);
  assert.equal(r.status,200);assert.deepEqual(await r.json(),{status:"ready",environment:"staging"});
  assert.equal((await handle(req,{},transport)).status,503);
  assert.equal((await handle(req,env,async()=>new Response("",{status:401}))).status,503);
  assert.equal((await handle(req,{...env,BOOKS:{async head(){throw Error("outage");}}},transport)).status,503);
});

test("readiness diagnoses dependencies independently and rejects redirects",async()=>{
  const req=new Request("https://test.invalid/ready");
  const env={SUPABASE_PUBLISHABLE_KEY:"sb_publishable_test",BOOKS:{async head(){return null;}}};
  const ok=async()=>Response.json({});
  let r=await handle(req,{...env,SUPABASE_PUBLISHABLE_KEY:"invalid"},ok);
  assert.equal(r.status,503);assert.deepEqual((await r.json()).checks,{r2:"ok",supabase:"key_missing_or_invalid_format"});
  r=await handle(req,{...env,BOOKS:undefined},ok);
  assert.equal(r.status,503);assert.deepEqual((await r.json()).checks,{r2:"binding_missing",supabase:"ok"});
  r=await handle(req,env,async()=>new Response(null,{status:302,headers:{Location:"https://example.invalid/"}}));
  assert.equal(r.status,503);assert.deepEqual((await r.json()).checks,{r2:"ok",supabase:"http_302"});
  r=await handle(req,env,async()=>{throw Error("sensitive internal detail");});
  assert.equal(r.status,503);assert.deepEqual((await r.json()).checks,{r2:"ok",supabase:"probe_failed"});
});

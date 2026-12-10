import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {join} from "node:path";
import {createHash} from "node:crypto";
import {handle,validLivingManifest} from "./worker-under-test.mjs";

const root=process.env.LIVING_FIXTURE;
assert.ok(root,"real verified package fixture required");
const read=(name)=>readFileSync(join(root,name));
const hash=(data)=>createHash("sha256").update(data).digest("hex");
const manifestBytes=read("manifest.json"), manifest=JSON.parse(manifestBytes);
const receipt=JSON.parse(read("candidate-receipt.json"));
const original=JSON.parse(read("fixture-row.json"));
const release=original.sha256,prefix="books/"+original.book_id+"/living/"+release+"/v1/";
const row={...original,bytes:1190000,object_key:"books/"+original.book_id+"/"+original.version+"/"+release+".pdf"};
assert.equal(hash(manifestBytes),receipt.manifest_sha256);
assert.equal(validLivingManifest(manifest,row),true);
assert.equal(manifest.elements.length,6);
assert.equal(manifest.assets.length,3);

function fixture({active=row,verified=true,allowed=true,auth=true,mutate=null}={}){
 const objects=new Map(),reads=[];
 function put(key,data,metadata=hash(data)){objects.set(key,{data:Buffer.from(data),metadata})}
 const pointer=Buffer.from(JSON.stringify({schema_version:1,manifest_sha256:receipt.manifest_sha256}));
 put(prefix+"current.json",pointer);
 put(prefix+"manifests/"+receipt.manifest_sha256+".json",manifestBytes);
 for(const a of manifest.assets)put(prefix+"blobs/"+a.sha256,read("blobs/"+a.sha256));
 if(mutate)mutate(objects,put);
 const env={SUPABASE_PUBLISHABLE_KEY:"sb_publishable_fixture",BOOKS:{async get(key){
  reads.push(key);
  const o=objects.get(key);if(!o)return null;
  const bytes=Uint8Array.from(o.data);
  return {size:bytes.length,customMetadata:{sha256:o.metadata},body:new Blob([bytes]).stream(),arrayBuffer:async()=>bytes.buffer};
 }}};
 const transport=async(url)=>{
  if(url.includes("/auth/v1/user"))return Response.json(auth?{id:"fixture-student"}:{},{status:auth?200:401});
  if(url.includes("scholar_verified_student"))return Response.json(verified);
  if(url.includes("scholar_has_library_access"))return Response.json(allowed);
  if(url.includes("/scholar_releases?"))return Response.json(active?[active]:[]);
  throw Error("unexpected upstream route");
 };
 const request=(suffix="",token="Bearer a.b.c")=>handle(new Request("https://fixture.invalid/v1/books/UYM-008/living/"+release+suffix,{headers:token?{Authorization:token}:{}}),env,transport);
 return {request,reads};
}
test("real candidate manifest is served byte-for-byte",async()=>{
 const f=fixture(),r=await f.request();
 assert.equal(r.status,200);assert.equal(r.headers.get("x-scholar-sha256"),receipt.manifest_sha256);
 assert.equal(r.headers.get("cache-control"),"private, no-store");
 assert.deepEqual(Buffer.from(await r.arrayBuffer()),manifestBytes);
});
test("all actual source assets are returned byte-for-byte with attachment controls",async()=>{
 const f=fixture();
 for(const a of manifest.assets){
  const r=await f.request("/assets/"+a.sha256);
  assert.equal(r.status,200);assert.equal(r.headers.get("content-type"),a.media_type);
  assert.equal(r.headers.get("content-disposition"),"attachment");
  assert.equal(r.headers.get("x-scholar-sha256"),a.sha256);
  const data=Buffer.from(await r.arrayBuffer());assert.equal(hash(data),a.sha256);
  assert.deepEqual(data,read("blobs/"+a.sha256));
 }
});
test("missing auth, verification and membership never read object storage",async()=>{
 for(const [opts,token,status] of [[{},null,401],[{auth:false},"Bearer a.b.c",401],[{verified:false},"Bearer a.b.c",403],[{allowed:false},"Bearer a.b.c",403]]){
  const f=fixture(opts);assert.equal((await f.request("",token)).status,status);assert.equal(f.reads.length,0);
 }
});
test("old release cannot access package after active PDF changes",async()=>{
 const sha="e".repeat(64),active={...row,sha256:sha,version:"0.1.2",object_key:"books/UYM-008/0.1.2/"+sha+".pdf"};
 const f=fixture({active});assert.equal((await f.request()).status,409);assert.equal(f.reads.length,0);
});
test("manifest source or version mismatch is denied",async()=>{
 for(const active of [{...row,source_commit:"c".repeat(40)},{...row,version:"0.1.2",object_key:"books/UYM-008/0.1.2/"+release+".pdf"}]){
  const f=fixture({active});assert.equal((await f.request()).status,503);
 }
});
test("missing pointer, corrupt manifest and unlisted asset fail closed",async()=>{
 const missing=fixture({mutate:o=>o.delete(prefix+"current.json")});assert.equal((await missing.request()).status,404);
 const corrupt=fixture({mutate:o=>{const k=prefix+"manifests/"+receipt.manifest_sha256+".json";o.get(k).data[0]^=1}});
 assert.equal((await corrupt.request()).status,503);
 const f=fixture();assert.equal((await f.request("/assets/"+"9".repeat(64))).status,404);
 assert.equal(f.reads.length,2);
});
test("wrong asset metadata is denied before bytes are served",async()=>{
 const a=manifest.assets[0],f=fixture({mutate:o=>{o.get(prefix+"blobs/"+a.sha256).metadata="9".repeat(64)}});
 assert.equal((await f.request("/assets/"+a.sha256)).status,503);
});

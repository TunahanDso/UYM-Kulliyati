import test from "node:test";
import assert from "node:assert/strict";
import {validLivingManifest,handle} from "../src/index.mjs";
const sha="a".repeat(64),commit="b".repeat(40);
const row={book_id:"UYM-001",version:"0.1.1",sha256:sha,source_commit:commit};
const base={schema_version:1,book_id:row.book_id,version:row.version,pdf_sha256:sha,source_commit:commit,pages:2,assets:[],elements:[{id:"eq-1",kind:"formula",page:1,rect:[.1,.2,.8,.1],title:"Güç",description:"Toplam güç",latex:"P=VI",source:{file:"main.tex",start:5,end:7,sha256:sha}}]};
test("valid release-bound native formula",()=>assert.equal(validLivingManifest(base,row),true));
test("reject a different PDF, source commit or version",()=>{
 for(const patch of [{pdf_sha256:"c".repeat(64)},{source_commit:"c".repeat(40)},{version:"0.1.2"}])assert.equal(validLivingManifest({...base,...patch},row),false);
});
test("reject broken source range and off-page coordinates",()=>{
 for(const patch of [{rect:[.9,.2,.2,.1]},{page:3},{source:{file:"main.tex",start:9,end:5,sha256:sha}}])assert.equal(validLivingManifest({...base,elements:[{...base.elements[0],...patch}]},row),false);
});
test("reject nonexistent or non-raster visual asset",()=>assert.equal(validLivingManifest({...base,elements:[{...base.elements[0],kind:"figure",asset_sha256:sha}]},row),false));
test("unauthenticated package cannot reach R2",async()=>{
 const r=await handle(new Request("https://example.invalid/v1/books/UYM-001/living/"+sha),{});
 assert.equal(r.status,401);
});
test("no library access cannot reach R2",async()=>{
 const transport=async url=>new Response(JSON.stringify(url.includes("/auth/v1/user")?{id:"student"}:url.includes("verified_student")?true:false),{status:200});
 const env={SUPABASE_PUBLISHABLE_KEY:"sb_publishable_test",BOOKS:{get(){throw Error("should not access R2")}}};
 const r=await handle(new Request("https://example.invalid/v1/books/UYM-001/living/"+sha,{headers:{Authorization:"Bearer a.b.c"}}),env,transport);
 assert.equal(r.status,403);
});

test("native page must be complete and include all mapped materials",()=>{
 const native={page:1,coverage:"complete_reviewed",blocks:[{kind:"paragraph",text:"Toplam güç",source:base.elements[0].source},{kind:"material",element_id:"eq-1"}]};
 assert.equal(validLivingManifest({...base,reading_pages:[native]},row),true);
 for(const patch of [{coverage:"partial"},{page:2},{blocks:native.blocks.slice(0,1)},{blocks:[...native.blocks,{kind:"material",element_id:"eq-1"}]}])assert.equal(validLivingManifest({...base,reading_pages:[{...native,...patch}]},row),false);
});

test("QA-only manifest never becomes learner content",()=>assert.equal(validLivingManifest({...base,qa_only:true},row),false));

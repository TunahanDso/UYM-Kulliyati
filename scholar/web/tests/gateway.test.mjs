import test from "node:test";
import assert from "node:assert/strict";
import gateway from "../src/worker.mjs";

const request = (path, init) => new Request("https://scholar.example"+path,init);
test("unknown API paths never reach upstream", async () => {
  const response = await gateway.fetch(request("/api/admin"),{SCHOLAR_API:{fetch(){throw new Error("unexpected");}}});
  assert.equal(response.status,404);
});
test("missing binding fails closed", async () => {
  assert.equal((await gateway.fetch(request("/api/v1/books"),{})).status,503);
});
test("book request forwards authorization and range without cookies", async () => {
  const env={SCHOLAR_API:{async fetch(req){
    assert.equal(new URL(req.url).pathname,"/v1/books/UYM-001/pdf");
    assert.equal(req.headers.get("Authorization"),"Bearer test");
    assert.equal(req.headers.get("Range"),"bytes=0-9");
    assert.equal(req.headers.get("Cookie"),null);
    return new Response("0123456789",{status:206,headers:{"Content-Range":"bytes 0-9/100","Set-Cookie":"unexpected=1"}});
  }}};
  const response=await gateway.fetch(request("/api/v1/books/UYM-001/pdf",{headers:{Authorization:"Bearer test",Range:"bytes=0-9",Cookie:"private=1"}}),env);
  assert.equal(response.status,206);
  assert.equal(response.headers.get("Content-Range"),"bytes 0-9/100");
  assert.equal(response.headers.get("Set-Cookie"),null);
  assert.equal(response.headers.get("Cache-Control"),"private, no-store");
  assert.equal(await response.text(),"0123456789");
});
test("upstream redirects are rejected",async()=>{
  const response=await gateway.fetch(request("/api/v1/books"),{SCHOLAR_API:{fetch:async()=>Response.redirect("https://other.example")}});
  assert.equal(response.status,502);
});
test("write methods are rejected",async()=>{
  assert.equal((await gateway.fetch(request("/api/v1/books",{method:"POST"}),{})).status,405);
});
test("non API routes reach assets",async()=>{
  const response=await gateway.fetch(request("/library"),{ASSETS:{fetch:async()=>new Response("app")}});
  assert.equal(await response.text(),"app");
});

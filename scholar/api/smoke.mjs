// Public deployment probe. No credentials, no file downloads, no mutations.
import assert from "node:assert/strict";
const base = new URL(process.argv[2] ?? "");
if (base.protocol!=="https:" || !/^uym-scholar-api-staging\.[a-z0-9-]+\.workers\.dev$/.test(base.hostname) ||
    base.username || base.password || base.port || base.pathname!=="/" || base.search || base.hash) {
  throw Error("Use the exact staging workers.dev origin printed by Wrangler.");
}
async function check(path,status,validate,method="GET",headers={}) {
  const res=await fetch(new URL(path,base),{method,headers,redirect:"error",signal:AbortSignal.timeout(15000)});
  assert.equal(res.status,status,path);
  assert.match(res.headers.get("cache-control")??"",/no-store/);
  if(validate) validate(await res.json());
  console.log("PASS",method,path,status);
}
await check("/health",200,b=>{assert.equal(b.service,"uym-scholar");assert.equal(b.environment,"staging");});
await check("/ready",200,b=>assert.equal(b.status,"ready"));
await check("/v1/books",401);
await check("/v1/books/UYM-003/pdf",401);
await check("/v1/books/UYM-003/pdf",401,null,"HEAD");
await check("/v1/books/UYM-999/pdf",404);
await check("/v1/books/UYM-003/pdf",405,null,"POST");
console.log("Public staging checks passed. Authenticated and populated-catalog tests remain.");

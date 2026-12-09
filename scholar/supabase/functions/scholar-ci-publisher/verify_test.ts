import {createLocalJWKSet,exportJWK,generateKeyPair,SignJWT} from "npm:jose@5.10.0";
import {authenticate,authorize,validate,REPO,PIN,ISSUER,AUDIENCE,BOOKS} from "./verify.ts";
const book="UYM-004",ref="refs/heads/"+BOOKS[book].branch,sha="a".repeat(40),now=Math.floor(Date.now()/1000);
const claims={repository:REPO,repository_id:"1320501179",event_name:"push",runner_environment:"github-hosted",ref,sha,job_workflow_sha:PIN,job_workflow_ref:REPO+"/.github/workflows/scholar-book-event.yml@"+PIN,workflow_ref:REPO+"/.github/workflows/scholar-book-publish.yml@"+ref,sub:"repo:"+REPO+":ref:"+ref,run_id:"48294680780",run_attempt:"1",jti:"test-id",iat:now,nbf:now-1,exp:now+240,iss:ISSUER,aud:AUDIENCE};
function assert(v:unknown){if(!v)throw Error("assertion failed")}
function rejects(fn:()=>unknown){try{fn()}catch{return}throw Error("expected rejection")}
async function rejectsAsync(fn:()=>Promise<unknown>){try{await fn()}catch{return}throw Error("expected rejection")}
function candidate(){
 const id=authorize(claims),hash="b".repeat(64);
 return {version:id.version,object_key:"books/"+book+"/"+id.version+"/"+hash+".pdf",catalog:{schema_version:1,book_id:book,title:BOOKS[book].title,edition:"preview",source_commit:sha,total_chapters:30,draft_chapters:1,included_chapters:1,chapters:Array.from({length:30},(_,i)=>({number:i+1,title:"Test "+(i+1),status:i===0?"draft":"planned",included:i===0})),artifact:{sha256:hash,bytes:1000,pages:10}}}
}
Deno.test("only exact repository, branch, caller and pinned reusable workflow",()=>{
 assert(authorize(claims).book===book);
 for(const [k,v] of Object.entries({repository:"evil/repo",repository_id:"0",event_name:"pull_request",runner_environment:"self-hosted",ref:"refs/heads/main",job_workflow_sha:"b".repeat(40),job_workflow_ref:"other",workflow_ref:"other",sha:"bad",run_id:"0",sub:"repo:other",jti:""}))rejects(()=>authorize({...claims,[k]:v}));
});
Deno.test("cryptographic signature, audience, issuer and expiration",async()=>{
 const {privateKey,publicKey}=await generateKeyPair("RS256"),jwk=await exportJWK(publicKey);
 const key=createLocalJWKSet({keys:[{...jwk,kid:"test",alg:"RS256"}]});
 const sign=(c:Record<string,unknown>)=>new SignJWT(c).setProtectedHeader({alg:"RS256",kid:"test"}).sign(privateKey);
 assert((await authenticate(await sign(claims),key)).source===sha);
 for(const c of [{aud:"wrong"},{iss:"wrong"},{iat:now-1000,nbf:now-1000,exp:now-600},{job_workflow_sha:"b".repeat(40)}])await rejectsAsync(async()=>authenticate(await sign({...claims,...c}),key));
 const forged=await generateKeyPair("RS256");
 await rejectsAsync(async()=>authenticate(await new SignJWT(claims).setProtectedHeader({alg:"RS256",kid:"test"}).sign(forged.privateKey),key));
});
Deno.test("validated payload bound to signed book, source and run identity",()=>{
 const id=authorize(claims);assert(validate(candidate(),id).p_book===book);
 for(const field of ["version","object_key"]){const c=candidate();Object.assign(c,{[field]:"wrong"});rejects(()=>validate(c,id))}
 for(const field of ["book_id","source_commit","title","edition","total_chapters","draft_chapters","included_chapters"]){const c=candidate();Object.assign(c.catalog,{[field]:"wrong"});rejects(()=>validate(c,id))}
 const c=candidate();c.catalog.chapters[2].included=true;rejects(()=>validate(c,id));
 const d=candidate();d.catalog.artifact.bytes=104857601;rejects(()=>validate(d,id));
 const e=candidate();e.catalog.chapters[0].status="planned";rejects(()=>validate(e,id));
});

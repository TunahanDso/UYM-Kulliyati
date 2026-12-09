import {createRemoteJWKSet,jwtVerify,type JWTVerifyGetKey,type JWTPayload} from "npm:jose@5.10.0";
export const REPO="TunahanDso/UYM-Kulliyati";
export const PIN="5d38b94e37972c87c054abadc45d083840718db5";
export const ISSUER="https://token.actions.githubusercontent.com";
export const AUDIENCE="urn:uym-scholar:preview-publisher:v1";
export const BOOKS={
 "UYM-004":{branch:"work/uym-004-embedded-architecture",title:"Modern Gömülü Sistem Mimarisi",total:30},
 "UYM-005":{branch:"work/uym005-power-motion",title:"Güç Elektroniği, Elektrik Makineleri ve Hareket Sistemleri",total:32},
 "UYM-006":{branch:"work/uym-006-modern-robotics",title:"Modern Robotik: Kinematik, Dinamik ve Hareket",total:31},
 "UYM-007":{branch:"work/uym007-perception-foundations",title:"Algılama, Sensör Füzyonu ve Makine Görüsü",total:38}
} as const;
export type Book=keyof typeof BOOKS;
const HEX40=/^[a-f0-9]{40}$/,HEX64=/^[a-f0-9]{64}$/,RUN=/^[1-9][0-9]{0,19}$/;
const remote=createRemoteJWKSet(new URL(ISSUER+"/.well-known/jwks"),{timeoutDuration:5000,cooldownDuration:30000});
export function authorize(c:JWTPayload){
 const book=(Object.keys(BOOKS) as Book[]).find(b=>c.ref==="refs/heads/"+BOOKS[b].branch);
 if(!book||c.repository!==REPO||c.repository_id!=="1320501179"||c.event_name!=="push"||c.runner_environment!=="github-hosted"||
 c.job_workflow_sha!==PIN||c.job_workflow_ref!==REPO+"/.github/workflows/scholar-book-event.yml@"+PIN||
 c.workflow_ref!==REPO+"/.github/workflows/scholar-book-publish.yml@"+c.ref||
 c.sub!=="repo:"+REPO+":ref:"+c.ref||typeof c.sha!=="string"||!HEX40.test(c.sha)||
 typeof c.run_id!=="string"||!RUN.test(c.run_id)||typeof c.run_attempt!=="string"||!RUN.test(c.run_attempt)||
 typeof c.jti!=="string"||!c.jti||typeof c.iat!=="number"||typeof c.exp!=="number"||c.exp<=c.iat||c.exp-c.iat>600)
 throw Error("Forbidden workflow");
 return {book,source:c.sha,version:"0.1."+c.run_id};
}
export async function authenticate(token:string,key:JWTVerifyGetKey=remote){
 if(token.length>16000)throw Error("Token too large");
 const {payload}=await jwtVerify(token,key,{issuer:ISSUER,audience:AUDIENCE,algorithms:["RS256"],requiredClaims:["iat","exp","nbf","jti","sub"],maxTokenAge:"5m",clockTolerance:15});
 return authorize(payload);
}
function obj(x:unknown):Record<string,unknown>{if(!x||typeof x!=="object"||Array.isArray(x))throw Error("Invalid object");return x as Record<string,unknown>}
function keys(o:Record<string,unknown>,expected:string[]){if(Object.keys(o).length!==expected.length||!expected.every(k=>Object.hasOwn(o,k)))throw Error("Unexpected fields")}
function integer(x:unknown,min:number,max:number):x is number{return typeof x==="number"&&Number.isSafeInteger(x)&&x>=min&&x<=max}
export function validate(raw:unknown,id:ReturnType<typeof authorize>){
 const body=obj(raw);keys(body,["catalog","version","object_key"]);
 const c=obj(body.catalog);keys(c,["schema_version","book_id","title","edition","total_chapters","draft_chapters","included_chapters","chapters","source_commit","artifact"]);
 const plan=BOOKS[id.book];
 if(c.schema_version!==1||c.book_id!==id.book||c.source_commit!==id.source||body.version!==id.version||c.title!==plan.title||c.edition!=="preview"||!Array.isArray(c.chapters)||c.chapters.length!==plan.total)throw Error("Identity mismatch");
 let drafts=0,included=0,closed=false;
 for(const [i,x] of c.chapters.entries()){
   const ch=obj(x);keys(ch,["number","title","status","included"]);
   if(ch.number!==i+1||typeof ch.title!=="string"||!ch.title.trim()||ch.title.length>300||!["draft","planned"].includes(ch.status as string)||typeof ch.included!=="boolean")throw Error("Invalid chapter");
   if(ch.status==="draft")drafts++;
   if(ch.included){if(closed||ch.status!=="draft")throw Error("Invalid chapter prefix");included++}else closed=true;
 }
 if(included<1||c.total_chapters!==plan.total||c.draft_chapters!==drafts||c.included_chapters!==included)throw Error("Invalid counts");
 const a=obj(c.artifact);keys(a,["sha256","bytes","pages"]);
 if(typeof a.sha256!=="string"||!HEX64.test(a.sha256)||!integer(a.bytes,1,104857600)||!integer(a.pages,included,100000))throw Error("Invalid PDF");
 const key="books/"+id.book+"/"+id.version+"/"+a.sha256+".pdf";
 if(body.object_key!==key)throw Error("Invalid storage key");
 return {p_book:id.book,p_title:plan.title,p_source:id.source,p_version:id.version,p_sha:a.sha256,p_bytes:a.bytes,p_pages:a.pages,p_chapters:c.chapters};
}

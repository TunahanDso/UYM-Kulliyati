import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {quote,verifySettlement,scholarLevel,forumWeek} from "./domain.mjs";
const policy=JSON.parse(readFileSync(new URL("./policy.json",import.meta.url),"utf8"));
test("approved prices and annual discount use integer kuruş",()=>{
 for(const [id,amount] of [["department.monthly",14900],["department.annual",149000],["unlimited.monthly",24900],["unlimited.annual",249000],["publication.single",4999]]) {
 const p=policy.products.find(x=>x.id===id);assert.equal(p.amount_minor,amount);
 }
 assert.equal(12*14900-149000,29800);assert.equal(12*24900-249000,49800);
});
test("scope and publication target are mandatory and exclusive",()=>{
 assert.equal(quote(policy,"department.monthly",{departmentId:"mechatronics"}).amountMinor,14900);
 assert.throws(()=>quote(policy,"department.monthly"));
 assert.throws(()=>quote(policy,"unlimited.monthly",{departmentId:"mechatronics"}));
 assert.throws(()=>quote(policy,"publication.single"));
 assert.equal(quote(policy,"publication.single",{publicationId:"article-id"}).amountMinor,4999);
 assert.throws(()=>quote(policy,"professional"));
});
test("settlement rejects mismatched amount/currency/order/status",()=>{
 const order={id:"o1",...quote(policy,"unlimited.monthly")};
 const receipt={orderId:"o1",status:"paid",providerPaymentId:"p1",currency:"TRY",amountMinor:24900};
 assert.equal(verifySettlement(order,receipt),true);
 for(const patch of [{amountMinor:1},{currency:"USD"},{orderId:"o2"},{status:"pending"},{providerPaymentId:""}])assert.equal(verifySettlement(order,{...receipt,...patch}),false);
});
test("all reputation boundaries and vote-only policy",()=>{
 assert.equal(policy.reputation.source,"publication_reader_vote");
 for(const [n,rank] of [[0,"I"],[99,"I"],[100,"II"],[299,"II"],[300,"III"],[749,"III"],[750,"IV"],[1499,"IV"],[1500,"V"],[2999,"V"],[3000,"VI"]]) assert.equal(scholarLevel(policy,n).rank,rank);
 assert.throws(()=>scholarLevel(policy,-1));
});
test("Istanbul weekly boundary",()=>{
 assert.equal(forumWeek(policy,new Date("2026-12-06T20:59:59Z")),"2026-11-30");
 assert.equal(forumWeek(policy,new Date("2026-12-06T21:00:00Z")),"2026-12-07");
 assert.equal(forumWeek(policy,new Date("2027-01-01T12:00:00Z")),"2026-12-28");
});
test("only two campus scopes and four channels",()=>{
 assert.deepEqual(policy.community.group_scopes,["university","department"]);
 assert.equal(policy.community.channels.length,4);
 assert.equal(policy.community.forum.topics_per_week,1);
});

// Pure product domain: no payment provider, network, or database side effects.
// The backend must supply verified identity and payment records, never client assertions.
export function productById(policy,id) {
  const p=policy.products.find(p=>p.id===id);
  if(!p) throw new RangeError("unknown_product");
  return p;
}
export function quote(policy,id,{departmentId=null,publicationId=null}={}) {
  const p=productById(policy,id);
  const valid=x=>typeof x==="string" && x.trim()===x && x.length>0 && x.length<=100;
  if(p.scope==="department"?!valid(departmentId):departmentId!==null) throw new Error("invalid_department");
  if(p.kind==="publication"?!valid(publicationId):publicationId!==null) throw new Error("invalid_publication");
  return {productId:id,currency:policy.currency,amountMinor:p.amount_minor,departmentId,publicationId};
}
export function verifySettlement(order,receipt) {
  return typeof order.id==="string" && order.id.length>0 && receipt.orderId===order.id &&
    receipt.status==="paid" && typeof receipt.providerPaymentId==="string" && receipt.providerPaymentId.length>0 &&
    receipt.currency===order.currency && Number.isSafeInteger(receipt.amountMinor) &&
    receipt.amountMinor===order.amountMinor && receipt.amountMinor>0;
}
export function scholarLevel(policy,score) {
  if(!Number.isSafeInteger(score)||score<0) throw new RangeError("invalid_score");
  return [...policy.reputation.levels].reverse().find(l=>score>=l.min);
}
// Calendar week key in Istanbul, independent of host timezone and user device clock.
// Call with a server clock for enforcement; atomic DB uniqueness is still required.
export function forumWeek(policy,instant) {
  const parts=new Intl.DateTimeFormat("en-CA",{timeZone:policy.community.forum.timezone,year:"numeric",month:"2-digit",day:"2-digit"}).formatToParts(instant);
  const part=k=>Number(parts.find(p=>p.type===k).value);
  const d=new Date(Date.UTC(part("year"),part("month")-1,part("day")));
  d.setUTCDate(d.getUTCDate()-(d.getUTCDay()+6)%7);
  return d.toISOString().slice(0,10);
}

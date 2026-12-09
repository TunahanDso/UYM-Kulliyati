const assert=require("node:assert/strict");
const {advanceWheel,emptyWheelState}=require("./readerNavigation.js");
let s=emptyWheelState();
function step(t,delta,edge,ready=true){const n=advanceWheel(s,t,delta,edge,ready);s=n.state;return n.turn}
assert.equal(step(0,70,false),false);
assert.equal(step(25,65,true),false); // same gesture reaches edge
assert.equal(step(80,12,true),false); // inertia
assert.equal(step(280,20,true),false); // fresh gesture at edge
assert.equal(step(300,20,true),true);
assert.equal(step(320,90,true),false); // one turn per gesture
assert.equal(step(350,80,true,false),false);
assert.equal(step(390,70,true),false);
assert.equal(step(600,60,true),true);
s=emptyWheelState();
assert.equal(step(0,-45,true),true);
assert.equal(step(15,-80,true),false);
s=emptyWheelState();
assert.equal(step(0,100,true,false),false);
assert.equal(step(60,100,true,true),false);
assert.equal(step(250,100,true,true),true);
console.log("Reader wheel gesture checks passed");

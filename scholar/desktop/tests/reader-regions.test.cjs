// Compile readerRegions.ts to CommonJS, then run beside this test with Node.
const assert=require("node:assert/strict");
const {detectEditorialBoxes}=require("./readerRegions.js");
const width=500,height=700,data=new Uint8ClampedArray(width*height*4).fill(255);
function fill(x,y,w,h,color){for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++){const p=(j*width+i)*4;data.set([...color,255],p)}}
fill(70,80,360,12,[24,58,82]);fill(70,92,360,54,[233,244,251]);fill(70,200,360,14,[139,93,24]);fill(70,214,360,130,[255,247,226]);
fill(70,390,360,1,[24,58,82]); // thin line is not a box
fill(100,450,40,12,[24,58,82]); // short heading is not a box
const regions=detectEditorialBoxes({width,height,data});
assert.equal(regions.length,2);
assert.ok(Math.abs(regions[0].y-80/height)<.01);
assert.ok(Math.abs(regions[1].h-144/height)<.02);
assert.equal(detectEditorialBoxes({width:50,height:50,data:new Uint8ClampedArray(10000)}).length,0);
console.log("Reader editorial region tests passed");

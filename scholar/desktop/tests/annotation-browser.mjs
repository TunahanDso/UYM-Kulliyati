import {chromium} from "playwright";
import assert from "node:assert/strict";
const browser=await chromium.launch({headless:true});
try{
 const page=await browser.newPage({viewport:{width:1200,height:1100}});
 const errors=[];page.on("pageerror",e=>errors.push(String(e)));
 await page.goto("http://127.0.0.1:1420/tests/annotation-fixture.html");
 const svg=page.locator("svg.markup-layer");await svg.waitFor();
 const read=async()=>JSON.parse(await page.locator("#marks").innerText());
 const pos=async(x,y)=>{const b=await svg.boundingBox();return {x:b.x+x*b.width,y:b.y+y*b.height}};
 async function drag(a,b,button="left"){const p=await pos(...a),q=await pos(...b);await page.mouse.move(p.x,p.y);await page.mouse.down({button});await page.mouse.move(q.x,q.y,{steps:12});await page.mouse.up({button})}
 await page.getByRole("button",{name:"Sayfada metin kutusu çiz",exact:true}).click();
 await drag([.12,.12],[.45,.3]);
 const input=page.getByRole("textbox",{name:"Sayfa üzerindeki metin kutusu"});await input.waitFor();
 await input.fill("Birinci satır\nİkinci satır");await input.press("Control+Enter");
 assert.equal((await read())[0].kind,"textbox");assert.equal((await read())[0].text,"Birinci satır\nİkinci satır");
 await page.getByRole("button",{name:"Kalem",exact:true}).click();
 await drag([.16,.36],[.4,.4]);assert.equal((await read()).length,2);
 await page.getByRole("button",{name:"Oku",exact:true}).click();
 await drag([.08,.08],[.5,.45],"right");
 await page.getByText("2 işaret seçildi").waitFor();
 const old=await read();
 await page.getByRole("button",{name:"Taşı (sol tuşla sürükle)"}).click();
 await drag([.28,.21],[.48,.41]);const moved=await read();
 assert.ok(moved[0].box.x>old[0].box.x+.15);
 assert.ok(moved[1].points[0].x>old[1].points[0].x+.15);
 // click outside selection, then select a single text box
 let p=await pos(.85,.8);await page.mouse.click(p.x,p.y);
 p=await pos(.35,.35);await page.mouse.click(p.x,p.y,{button:"right"});
 await page.getByRole("button",{name:"Metni düzenle"}).click();
 await input.fill("Düzenlenen metin");await input.press("Control+Enter");
 assert.equal((await read())[0].text,"Düzenlenen metin");
 const beforeResize=(await read())[0].box;
 await drag([beforeResize.x+beforeResize.w,beforeResize.y+beforeResize.h],[beforeResize.x+beforeResize.w+.05,beforeResize.y+beforeResize.h+.05]);
 assert.ok((await read())[0].box.w>beforeResize.w+.03);
 // Escape in text editor must discard the edit.
 p=await pos(.36,.36);await page.mouse.click(p.x,p.y,{button:"right"});
 await page.getByRole("button",{name:"Metni düzenle"}).click();await input.fill("İptal edilecek");await input.press("Escape");
 assert.equal((await read())[0].text,"Düzenlenen metin");
 p=await pos(.36,.36);await page.mouse.click(p.x,p.y,{button:"right"});
 await page.getByRole("button",{name:"Seçileni sil"}).click();
 assert.equal((await read()).length,1);assert.equal((await read())[0].kind,"ink");
 await page.getByRole("button",{name:"Sayfada metin kutusu çiz",exact:true}).click();
 p=await pos(.85,.85);await page.mouse.click(p.x,p.y);await input.waitFor();await input.fill("Tek tık");await input.press("Control+Enter");
 assert.equal((await read()).length,2);assert.equal((await read())[1].text,"Tek tık");
 assert.deepEqual(errors,[]);
 console.log("Browser annotation interactions passed");
}finally{await browser.close()}

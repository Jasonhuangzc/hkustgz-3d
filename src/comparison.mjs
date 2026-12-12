import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import path from 'node:path';import {pathToFileURL} from 'node:url';
const b=await chromium.launch({headless:true,args:['--use-angle=metal','--enable-unsafe-swiftshader']});
try{
 const p=await b.newPage({offline:true,viewport:{width:1650,height:1140}});
 p.setDefaultTimeout(75000);
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(pathToFileURL(path.resolve('作品/日夜对照.html')).href);
 const fig=p.locator('figure');
 for(const i of [0,1,2,3,4,5,6,7,8,9,10,11,12]){
   if(i)await p.locator('nav button').nth(i).click();
   await p.locator('nav button').nth(i).locator('xpath=self::*[@aria-pressed="true"]').waitFor();
   await p.evaluate(async()=>{await Promise.all([...document.images].map(i=>i.decode()));await Promise.all(document.querySelector('figure').getAnimations().map(a=>a.finished))});
   assert.ok(await p.evaluate(()=>[...document.images].every(img=>img.naturalWidth===2048&&img.naturalHeight===1280)));
   if(!i){
      await fig.screenshot({path:'作品/日夜对照.jpg',quality:93});
      await p.focus('input');await p.keyboard.press('ArrowLeft');assert.equal(await p.inputValue('input'),'49');
   }
   const linked=await p.locator('header a').getAttribute('href');
   const params=new URLSearchParams(linked.split('#')[1]);
   assert.equal(params.get('view'),['水畔灯影','活动中心转角','体育馆南门','图书馆双拱','木阶水岸','临水仰望','校园中轴','中央河道','红鸟日晷','体育馆','校名墙','石座浮雕','星巴克'][i]);
   assert.equal(params.get('night'),i===0?'1':'0');
   const r=await fig.boundingBox();
   await p.mouse.move(r.x+r.width*.45,r.y+r.height*.45);await p.mouse.down();await p.mouse.move(r.x+r.width*.81,r.y+r.height*.45,{steps:6});await p.mouse.up();
   assert.ok(Number(await p.inputValue('input'))>78);console.log(await p.innerText('nav button[aria-pressed=true]'),'拖动通过');
 }
 await p.setViewportSize({width:390,height:844});await p.screenshot({path:'build/cmp-mobile.jpg',quality:90});
 assert.ok(await p.evaluate(()=>document.body.scrollWidth<=innerWidth));
 await p.focus('input');await p.keyboard.press('Home');
 await p.locator('header a').click();
 await p.waitForSelector('#cover.loaded');
 assert.equal(await p.innerText('#name'),'星巴克');
 assert.equal(await p.innerText('#clock [aria-pressed=true]'),'夜晚');
 console.log('对照页可进入同机位三维夜景');
 assert.deepEqual(errors,[]);
}finally{await b.close()}

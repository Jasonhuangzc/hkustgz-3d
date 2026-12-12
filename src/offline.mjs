import {chromium} from 'playwright';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const b=await chromium.launch({headless:true,args:['--use-angle=metal','--enable-unsafe-swiftshader']});
const errors=[];
try{
 const ctx=await b.newContext({viewport:{width:1100,height:720},reducedMotion:'reduce',offline:true});
 const p=await ctx.newPage();
 p.on('pageerror',e=>errors.push(e.message));
 p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
 await p.goto(pathToFileURL(path.resolve('作品/港科广三维校园.html')).href);
 await p.locator('#cover.loaded').waitFor({timeout:45000});
 await p.waitForTimeout(400);
 await p.click('#browse');
 const labels=await p.locator('#list button').allTextContents();assert.equal(labels.length,27);
 await p.locator('#filters button').filter({hasText:'近景'}).click();
 const details=await p.locator('#list button').allTextContents();
 assert.equal(details.length,14);
 for(let name of ['水畔灯影','星巴克','课间漫步','主入口','校名墙','红鸟日晷','石座浮雕','黑天鹅','天鹅理羽'])assert.ok(details.some(q=>q.startsWith(name)));
 console.log('近景筛选已验证',details.join('、'));
 await p.click('#close');
 const cameras=new Set();
 for(let i=0;i<27;i++){
  cameras.add(await p.innerText('#name'));
  await p.keyboard.press('ArrowRight');
  await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))));
 }
 assert.equal(cameras.size,27);assert.equal(await p.innerText('#name'),'水畔灯影');
 console.log('27 个机位均已访问');
 for(const [query,name] of [['咖啡','星巴克'],['双拱','图书馆双拱'],['天鹅之家','天鹅之家'],['活动中心转角','活动中心转角'],['体育馆南门','体育馆南门'],['行人','课间漫步'],['波纹','水畔灯影'],['校名牌','校名墙'],['雕刻','石座浮雕'],['黑天鹅','黑天鹅'],['理羽','天鹅理羽'],['E3','E3 科研楼'],['南5C','南区 5C'],['校徽','校名墙'],['操场','体育场']]){
  await p.click('#browse');await p.fill('#query',query);await p.keyboard.press('Enter');
  assert.equal(await p.innerText('#name'),name);console.log(query,name)
 }
 await p.click('#pins');await p.waitForTimeout(200);assert.ok(await p.locator('#labels button:visible').count()>0);
 await p.click('#pins');
 await p.click('#plus');await p.click('#minus');await p.click('#top');
 await p.click('#home');await p.waitForTimeout(360);assert.equal(await p.innerText('#name'),'校园中轴');
 const c=p.locator('#scene');
 async function snap(){return (await c.screenshot()).toString('base64').slice(-24000)}
 const orig=await snap();await p.mouse.move(410,312);await p.mouse.down();await p.mouse.move(600,358,{steps:6});await p.mouse.up();
 await p.waitForTimeout(700);const moved=await snap();assert.notEqual(orig,moved);
 await p.mouse.wheel(0,-440);await p.waitForTimeout(500);assert.notEqual(moved,await snap());
 await p.setViewportSize({width:390,height:844});await p.click('#campus');await p.waitForTimeout(500);
 await p.screenshot({path:'build/mobileAll.jpg',quality:89});
 for(const [name,night] of [['校名墙','0'],['石座浮雕','1'],['黑天鹅','0'],['天鹅理羽','1'],['课间漫步','0'],['水畔灯影','1']]){
   const url=pathToFileURL(path.resolve('作品/港科广三维校园.html'));
   url.hash=new URLSearchParams({view:name,night}).toString();
   await p.goto(url.href);
   await p.waitForFunction(([name,night])=>document.querySelector('#name').textContent===name&&document.querySelector('#clock [aria-pressed=true]').textContent===(night==='1'?'夜晚':'白天'),[name,night]);
 }
 console.log('三维交互已通过，网络访问和运行错误',errors.length);
 assert.deepEqual(errors,[]);
}finally{await b.close()}

/* 无网环境下核查日夜、机位、键盘、下载、手机端布局。 */
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const browser=await chromium.launch({headless:true,args:['--use-angle=metal','--enable-unsafe-swiftshader']});
const errors=[];
try{
 const ctx=await browser.newContext({offline:true,viewport:{width:1440,height:900}});
 const page=await ctx.newPage();
 page.on('pageerror',e=>errors.push(e.message));
 page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,220))});
 await page.goto(pathToFileURL(path.resolve('作品/港科广三维校园.html')).href);
 await page.waitForSelector('#cover.loaded',{timeout:45000});
 const settle=async (ms=0)=>{if(ms)await page.waitForTimeout(ms);await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))))};
 const selected=sel=>page.innerText(sel+' button[aria-pressed=true]');
 await settle(500);
 await page.click('#day');await settle(1050);
 await page.click('#dusk');await settle(1050);
 assert.equal(await selected('#clock'),'夜晚');
 await page.keyboard.press('n');await settle(1030);assert.equal(await selected('#clock'),'白天');
 await page.emulateMedia({reducedMotion:'reduce'});
 async function choose(q){
   await page.click('#browse');await page.fill('#query',q);await page.keyboard.press('Enter');await settle();
   assert.equal(await page.innerText('#name'),q);
 }
 async function sample(){
   return page.locator('#scene').evaluate(el=>{
     const ctx=el.getContext('webgl2');
     const canvas=document.createElement('canvas');canvas.width=56;canvas.height=42;
     const c=canvas.getContext('2d');
     window.dispatchEvent(new Event('resize'));
     return new Promise(done=>requestAnimationFrame(()=>{
       c.drawImage(el,0,0,56,42);
       let data=c.getImageData(0,0,56,42).data;
       const light=[];
       for(let i=0;i<data.length;i+=4)light.push(data[i]*.21+data[i+1]*.72+data[i+2]*.07);
       done(light);
     }));
   });
 }
 assert.equal(await page.locator('#seasons').count(),0);
 for(const name of ['水畔灯影','星巴克','临水仰望','天井连廊','图书馆水岸','课间漫步','黑天鹅','活动中心转角','体育馆南门','木阶水岸','图书馆双拱','天鹅之家']){
   await choose(name);
   const values=[];
   for(const time of ['白天','夜晚','白天']){
     await page.getByRole('button',{name:time,exact:true}).click();await settle();
     assert.equal(await selected('#clock'),time);
     assert.equal(await page.innerText('#name'),name);
     values.push(await sample());
   }
   // 桥下白天背阴，夜里环灯和倒影会同时变亮。逐像素检查两向变化，
   // 避免仅看全图均值时把高光与暗部相抵。露天场景仍要求整体明显变暗。
   const avg=row=>row.reduce((sum,v)=>sum+v,0)/row.length;
   const [day,dusk,again]=values;
   const diff=day.map((v,i)=>v-dusk[i]);
   const restore=avg(day.map((v,i)=>Math.abs(v-again[i])));
   const change=avg(diff.map(Math.abs));
   console.log(name,'白天、夜晚、恢复白天的平均亮度',values.map(a=>Math.round(avg(a))),'逐点变化与还原误差',change.toFixed(1),restore.toFixed(2));
   assert.ok(change>18 && restore<2);
   if(name==='星巴克'){
     // 日间深檐下玻璃和门头背阴，夜间检查字标及檐灯局部提亮，立柱和铺地仍需有暗部。
     const sign=diff.filter((v,i)=>i>=56*6&&i<56*16&&i%56>10&&i%56<45);
     assert.ok(avg(sign)<-20 && sign.some(v=>v< -56));
     assert.ok(diff.filter(v=>v>24).length>diff.length*.08);
   }else if(name==='天井连廊'){
     assert.ok(avg(day)>avg(dusk));
     assert.ok(diff.filter(v=>v>25).length>diff.length*.18);
     assert.ok(diff.filter(v=>v< -25).length>diff.length*.05);
   }else assert.ok(avg(day)>avg(dusk)+12);
 }
 await page.keyboard.press('n');await settle();
 for(const name of ['天井连廊','图书馆水岸','红鸟日晷','校园中轴']){
   await choose(name);assert.equal(await selected('#clock'),'夜晚');
 }
 const [download]=await Promise.all([page.waitForEvent('download'),page.click('#photo')]);
 assert.ok(download.suggestedFilename().includes('夜晚'));
 await download.saveAs('build/nightPicture.png');
 const fs=await import('node:fs');
 const data=fs.readFileSync('build/nightPicture.png');
 assert.equal(data.readUInt32BE(16),3840);assert.equal(data.readUInt32BE(20),2400);
 for(const [width,height] of [[320,640],[375,812],[390,844],[480,320],[568,320],[720,390],[844,390],[800,940],[1024,700]]){
   await page.setViewportSize({width,height});await settle();
   const overlapping=await page.evaluate(()=>{
     const boxes=['brand','clock','actions','tools','bar','searchbar'].map(s=>[s,document.getElementById(s).getBoundingClientRect()]);
     const conflicts=[];
     for(const [a,b] of boxes){
       if(b.left<0||b.right>innerWidth||b.bottom>innerHeight||b.top<0)conflicts.push(a);
       for(const [k,v] of boxes)if(a<k&&Math.min(b.bottom,v.bottom)>Math.max(b.top,v.top)&&Math.min(b.right,v.right)>Math.max(b.left,v.left))conflicts.push(a+'+'+k);
     }
     return conflicts;
   });
   console.log('屏幕',width,height,overlapping);
   if(overlapping.length)errors.push(width+' '+overlapping.join(' '));
   if(width===390||height===320||width===844)await page.screenshot({path:'build/night'+width+'.jpg',quality:90});
 }
 assert.deepEqual(errors,[]);console.log('日夜交互及离线检查通过');
}finally{await browser.close()}

import assert from 'node:assert/strict';
import fs from 'node:fs';
import {chromium} from 'playwright';
const url=process.argv[2]||'http://127.0.0.1:7893/';
const br=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=metal']});
const events=[],errors=[];
fs.mkdirSync('build/站点核验',{recursive:true});
try{
 for(const [w,h] of [[1280,800],[390,844],[375,812]]){
   const mobile=w<600;
   const ctx=await br.newContext({viewport:{width:w,height:h},reducedMotion:'reduce',isMobile:mobile,hasTouch:mobile});
   const p=await ctx.newPage();
   p.setDefaultTimeout(80000);
   p.on('pageerror',e=>{errors.push(e.message);console.error(e)});
   p.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(0,500));errors.push(m.text().slice(0,280))}});
   p.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())});
   if(w===375)await p.addInitScript(()=>{HTMLCanvasElement.prototype.getContext=()=>null});
   if(w===390)await p.route('**/mesh-*.bin',async route=>{await new Promise(r=>setTimeout(r,1800));await route.continue()});
   await p.goto(url,{waitUntil:'domcontentloaded'});
   if(w===375){
     await p.waitForSelector('#cover.still');
     await p.click('#galleryNext');await p.click('#timeSwitch');
     assert.equal(await p.innerText('#galleryName'),'星巴克');
     assert.equal(await p.innerText('#timeSwitch'),'看夜景');
     await p.screenshot({path:'build/站点核验/无硬件加速.jpg'});
     console.log('静态相册已验证');await ctx.close();continue;
   }
   if(mobile){await p.click('#galleryNext');await p.click('#timeSwitch')}
   await p.waitForSelector('#cover.loaded',{state:'attached'});
   await p.waitForTimeout(700);
   const frame=await p.evaluate(()=>({first:performance.getEntriesByName('first-contentful-paint')[0]?.startTime,ready:performance.getEntriesByName('campus-ready')[0]?.startTime,bytes:performance.getEntriesByType('resource').reduce((n,r)=>n+r.transferSize,0),view:document.querySelector('#name').textContent,mode:document.querySelector('#clock button[aria-pressed=true]').textContent}));
   console.log(w,frame);events.push(frame);
   assert.equal(frame.mode,mobile?'白天':'夜晚');assert.equal(frame.view,mobile?'星巴克':'水畔灯影');
   await p.screenshot({path:'build/站点核验/'+w+'.jpg',quality:93});
   await p.click('#browse');assert.equal(await p.locator('#list button').count(),27);
   await p.fill('#query','咖啡');await p.keyboard.press('Enter');await p.click('#dusk');
   await p.waitForTimeout(450);assert.equal(await p.innerText('#name'),'星巴克');
   await p.screenshot({path:'build/站点核验/'+w+'星巴克.jpg',quality:93});
   await p.click('[title="分享校园"]');await p.waitForSelector('#shareCampus[open]');await p.keyboard.press('Escape');
   await p.click('#tour');await p.waitForFunction(()=>document.querySelector('#name').textContent==='活动中心转角');await p.click('#tour');
   await ctx.close();
 }
 assert.deepEqual(errors,[]);fs.writeFileSync('build/站点核验/report.json',JSON.stringify(events));
}finally{await br.close()}

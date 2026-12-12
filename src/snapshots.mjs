/* 在离线网页中等比例导出机位，便于和光线追踪结果逐张核对。 */
import {chromium} from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';

const preset=JSON.parse(fs.readFileSync('src/views.json','utf8'));
const jobs=[...fs.readFileSync('src/previews.sh','utf8').matchAll(/(\d+):([01]):作品\/预览\/([^\s]+)/gu)];
const target='build/网页预览';
fs.mkdirSync(target,{recursive:true});
const b=await chromium.launch({headless:true,args:['--use-angle=metal','--enable-unsafe-swiftshader']});
try{
 const p=await b.newPage({offline:true,viewport:{width:2048,height:1280},reducedMotion:'reduce'});
 const errors=[];p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
 const url=pathToFileURL(path.resolve('作品/港科广三维校园.html'));
 await p.goto(url.href,{timeout:60000});
 await p.locator('#cover.loaded').waitFor({timeout:35000});
 await p.addStyleTag({content:'#ui,#restore,#cover {display:none!important}'});
 const shots=process.argv.slice(2);
 for(const [,idx,night,name] of jobs){
   if(shots.length&&!shots.includes(name.slice(0,2)))continue;
   const view=preset[Number(idx)-1][0];
   url.hash=new URLSearchParams({view,night});
   await p.goto(url.href);
   await p.waitForFunction(([view,night])=>document.getElementById('name').textContent===view&&document.body.classList.contains('night')===(night==='1'),[view,night]);
   await p.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
   const png=await p.screenshot({timeout:30000});
   assert.deepEqual(errors,[]);assert.ok(png.length>95000);
   assert.equal(png.readUInt32BE(16),2048);assert.equal(png.readUInt32BE(20),1280);
   fs.writeFileSync(path.join(target,name+'.png'),png);
   console.log(name);
 }
}finally{await b.close()}

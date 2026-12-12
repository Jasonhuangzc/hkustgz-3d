/* 动作与网页相机一致。在离线环境中保存原画，检查导出尺寸和界面恢复情况。 */
import {chromium} from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const names=JSON.parse(fs.readFileSync('src/views.json','utf8'));
const target=process.env.PHOTO_DIR||'作品/摄影';
fs.mkdirSync(target,{recursive:true});
const br=await chromium.launch({headless:true,args:['--use-angle=metal','--enable-unsafe-swiftshader']});
try{
 const p=await br.newPage({offline:true,viewport:{width:1728,height:1080},reducedMotion:'reduce'});
 const errors=[];p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
 const url=pathToFileURL(path.resolve('作品/港科广三维校园.html'));
 const shots=process.argv.length>2?process.argv.slice(2).map(Number):[30,-30,31,-31,29,27,28,37,-38,32,40,-40];
 for(const id of shots){
   const view=names[Math.abs(id)-1][0],night=id<0?'1':'0';
   url.hash=new URLSearchParams({view,night});
   await p.goto(url.href,{timeout:90000});await p.locator('#cover.loaded').waitFor({timeout:60000});
   await p.waitForFunction(([view,night])=>document.getElementById('name').textContent===view&&document.body.classList.contains('night')===(night==='1'),[view,night]);
   const [d]=await Promise.all([p.waitForEvent('download',{timeout:90000}),p.click('#photo',{timeout:60000})]);
   const filename=view+'·'+(id<0?'夜晚':'白天')+'.png';
   const file=path.join(target,filename);await d.saveAs(file);await d.delete();
   const png=fs.readFileSync(file);assert.deepEqual(errors,[]);assert.ok(png.length>640000);
   assert.equal(png.readUInt32BE(16),3840);assert.equal(png.readUInt32BE(20),2400);
   assert.deepEqual(await p.locator('#scene').evaluate(e=>[e.width,e.height]),[1728,1080]);
   console.log(filename,png.length);
 }
}finally{await br.close()}

/* 用固定屏幕比例逐一复核贴地机位。横竖屏来回切换后，预设相机应还原。 */
import {chromium} from 'playwright';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const browser=await chromium.launch({headless:true,args:['--use-angle=metal','--enable-unsafe-swiftshader']});
const output='build/竖屏校对';
fs.mkdirSync(output,{recursive:true});
try{
 const viewport={width:390,height:844};
 const p=await browser.newPage({viewport,deviceScaleFactor:2,offline:true,reducedMotion:'reduce'});
 const errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
 const pause=()=>p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))));
 const loc=pathToFileURL(path.resolve('作品/港科广三维校园.html'));
 await p.goto(loc.href,{timeout:60000});
 await p.locator('.loaded').waitFor({timeout:60000});
 await p.waitForTimeout(470);
 assert.equal(await p.innerText('#name'),'水畔灯影');
 const initial=await p.locator('#scene').screenshot();
 await p.setViewportSize({width:1440,height:900});await pause();
 await p.setViewportSize(viewport);await pause();
 const second=await p.locator('#scene').screenshot();
 assert.ok(Math.abs(second.length/initial.length-1)<.012,'竖屏切换后画面改变');
 await p.screenshot({path:output+'/首页.jpg',quality:94});
 const [file]=await Promise.all([p.waitForEvent('download',{timeout:60000}),p.click('#photo')]);
 await file.saveAs(output+'/竖屏原图.png');
 const pic=fs.readFileSync(output+'/竖屏原图.png');
 assert.equal(pic.readUInt32BE(16),Math.round(3840*390/844));assert.equal(pic.readUInt32BE(20),3840);
 await p.click('#browse');await p.locator('#filters button').filter({hasText:'近景'}).click();
 const names=await p.locator('#list button').evaluateAll(list=>list.map(m=>[...m.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('')));
 await p.click('#close');
 for(const view of names){
   loc.hash=new URLSearchParams({view,night:0});
   await p.goto(loc.href);
   await p.waitForFunction(n=>document.getElementById('name').textContent===n,view,{timeout:6000});await pause();
   await p.screenshot({path:output+'/'+view+'.jpg',quality:94});console.log(view);
 }
 assert.equal(names.length,14);assert.deepEqual(errors,[]);
 fs.copyFileSync(output+'/竖屏原图.png','作品/水畔灯影·竖屏.png');console.log('竖屏拍摄与旋转复核完成');
}finally{await browser.close()}

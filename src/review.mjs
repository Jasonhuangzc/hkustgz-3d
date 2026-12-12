/* 对照页上的旧图为按这次机位重拍的上版校园。旧图随作品归档，以便后续版本复核。 */
import {chromium} from 'playwright';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const b=await chromium.launch({headless:true});
try{
 const p=await b.newPage({offline:true,viewport:{width:1512,height:1150}});
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(pathToFileURL(path.resolve('作品/升级前后.html')).href);
 await p.waitForSelector('nav button[aria-pressed=true]');
 assert.equal(await p.locator('nav button').count(),10);
 let i=0;
 for(const btn of await p.locator('nav button').all()){
   await btn.click();
   await btn.locator('xpath=self::*[@aria-pressed="true"]').waitFor();
   await p.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())));
   assert.ok(await p.evaluate(()=>[...document.images].every(i=>i.naturalWidth===2048&&i.naturalHeight===1280)));
   const href=await p.locator('header a').getAttribute('href');
   const params=new URLSearchParams(href.split('#')[1]);assert.equal(params.get('night'),[1,3].includes(i)?'1':'0');
   assert.ok(params.get('view'));
   if(!i){
     await p.locator('input').focus();
     await p.keyboard.press('ArrowLeft');assert.equal(await p.inputValue('input'),'49');
     await p.keyboard.press('ArrowRight');await p.evaluate(()=>Promise.all(document.querySelector('figure').getAnimations().map(a=>a.finished)));
     await p.locator('figure').screenshot({path:'作品/升级前后.jpg',quality:95});
   }
   i++;
 }
 for(const width of [375,768,1300]){
    await p.setViewportSize({width,height:840});
    assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
 }
 assert.deepEqual(errors,[]);console.log('升级对照图、三维链接与滑杆通过',i);
}finally{await b.close()}

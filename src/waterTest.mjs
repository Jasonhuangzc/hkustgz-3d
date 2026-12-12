/* 用同一静止机位的无损截图检查水面更新、非水面稳定性和减少动态效果。 */
import {chromium} from 'playwright';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
import assert from 'node:assert/strict';
const b=await chromium.launch({headless:true,args:['--use-angle=metal','--enable-unsafe-swiftshader']});
const errors=[];
try{
 const ctx=await b.newContext({offline:true,viewport:{width:1000,height:625}});
 const p=await ctx.newPage();
 p.on('pageerror',e=>errors.push(e.message));
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
 p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
 const url=pathToFileURL(path.resolve('作品/港科广三维校园.html'));
 url.hash=new URLSearchParams({view:'水畔灯影',night:1});
 await p.goto(url.href);
 await p.locator('#cover.loaded').waitFor({timeout:30000});
 await p.keyboard.press('h');
 async function sample(){
   await p.waitForTimeout(620);
   return (await p.screenshot()).toString('base64');
 }
 async function movement(){
   const one=await sample(),two=await sample();
   return p.evaluate(async ([first,second])=>{
     async function pixels(data){
       const img=new Image();img.src='data:image/png;base64,'+data;await img.decode();
       const cv=document.createElement('canvas');cv.width=innerWidth;cv.height=innerHeight;
       const c=cv.getContext('2d');c.drawImage(img,0,0);
       return c.getImageData(0,0,innerWidth,innerHeight).data;
     }
     const a=await pixels(first),b=await pixels(second);
     const stats=(y0,y1)=>{
       let diff=0,total=0,lum=0;
       for(let y=y0;y<y1;y++)for(let x=110;x<890;x++){
         let i=(y*innerWidth+x)*4;
         for(let j=0;j<3;j++){diff+=Math.abs(a[i+j]-b[i+j]);lum+=a[i+j];total++;}
       }
       return [diff/total,lum/total];
     };
     return [stats(50,270),stats(466,595)];
   },[one,two]);
 }
 await p.waitForTimeout(540);
 for(const light of ['夜晚','白天']){
   if(light==='白天'){await p.keyboard.press('n');await p.waitForTimeout(1200)}
   const [upper,water]=await movement();console.log(light,'上部和水面各自的平均变化与亮度',upper,water);
   assert.ok(upper[1]>29&&water[1]>14);
   assert.ok(upper[0]<.8&&water[0]>1.3);
 }
 await p.emulateMedia({reducedMotion:'reduce'});
 const still=await movement();assert.ok(still.every(([v])=>v===0));
 console.log('静止机位水纹变化、减少动态效果和离线运行均已核验');
}finally{await b.close();if(errors.length)console.log(errors);assert.deepEqual(errors,[])}

import {chromium} from 'playwright';
import path from 'node:path';import {pathToFileURL} from 'node:url';import fs from 'node:fs';
const br=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=metal']});
try{
 const page=await br.newPage({viewport:{width:720,height:450},reducedMotion:'reduce'});
 page.on('pageerror',m=>console.log(m));page.on('console',m=>{if(m.type()==='error')console.log(m.text())});
 await page.goto(pathToFileURL(path.resolve('作品/港科广三维校园.html')).href+'#view=校园中轴&night=0');
 await page.locator('.loaded').waitFor({timeout:45000});await page.waitForTimeout(450);
 await page.click('#clean');
 const views=JSON.parse(fs.readFileSync('src/views.json','utf8'));
 for(let i=0;i<views.length;i++){
    if(i)await page.keyboard.press('ArrowRight');
    await page.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok()))));
    await page.screenshot({path:'build/check'+(i+1)+'.jpg',quality:92});console.log(i+1,views[i][0]);
 }
}finally{await br.close()}

import {chromium} from 'playwright';
import path from 'node:path';import {pathToFileURL} from 'node:url';
let br=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=metal']});
try{
let page=await br.newPage({viewport:{width:1440,height:900}});
page.on('console',m=>console.log(m.type(),m.text().slice(0,920)));
page.on('pageerror',m=>console.error('ERROR',m));
page.on('request',r=>{if(!r.url().startsWith('file:'))console.log('外部请求',r.url())});
await page.goto(pathToFileURL(path.resolve('作品/港科广三维校园.html')).href);
await page.locator('.loaded').waitFor({timeout:45000});
let shot=async(n,delay=2200)=>{await page.waitForTimeout(delay);console.log(n,await page.locator('#name').innerText());await page.screenshot({path:'build/web'+n+'.jpg',quality:91,timeout:12000})};
await shot('home',900);await page.click('#day');await page.waitForTimeout(1100);
await page.click('#campus');await shot('all');
await page.click('#pins');await shot('pins',600);
await page.click('#pins');await page.click('#browse');await page.fill('#query','红鸟');await shot('search',400);
await page.getByText('红鸟日晷',{exact:false}).last().click({timeout:5000});await shot('bird');
await page.click('#home');await page.waitForTimeout(2300);
await page.click('#dusk');await shot('night',1100);
await page.click('#day');await shot('day',1100);
await page.click('#tour');await page.waitForTimeout(1400);await page.click('#tour');
const [download]=await Promise.all([page.waitForEvent('download',{timeout:30000}),page.click('#photo')]);console.log('截图',download.suggestedFilename());await download.saveAs('build/shoot.png');
await page.setViewportSize({width:390,height:844});await page.click('#home');await shot('mobile');
}finally{await br.close()}

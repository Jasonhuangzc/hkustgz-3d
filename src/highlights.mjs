/* 由已渲染的校园实景机位排成一张近景预览。 */
import { chromium } from 'playwright';
import { pathToFileURL } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
const shots=[
 ['10-水畔灯影','行政楼 · 水畔灯影'],
 ['25-活动中心转角','大学活动中心 · 转角日光'],
 ['40-星巴克夜景','行政楼东翼 · 星巴克'],
 ['08-课间漫步','林荫步道 · 课间漫步'],
 ['23-黑天鹅','中央河道 · 黑天鹅']
];
const content=`<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<style>
*{margin:0;box-sizing:border-box}
main{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1106px 551px 551px;gap:6px;background:white}
figure{position:relative;overflow:hidden;background:#f6f7f6}
figure:first-child{grid-column:span 2}
img{width:100%;height:100%;object-fit:cover;object-position:50% 50%}
figure:first-child img{object-position:50% 54%}
figcaption{position:absolute;bottom:22px;left:24px;display:flex;align-items:center;gap:12px;background:#0b253de0;border-radius:6px;padding:10px 17px;color:white;font:500 20px "PingFang SC","Microsoft YaHei",sans-serif;letter-spacing:.07em}
figcaption::before{content:"";display:block;height:18px;width:3px;background:#edc98e}
</style>
<main>${shots.map(([file,label])=>`<figure><img src="${pathToFileURL(path.resolve('作品/预览/'+file+'.png')).href}"><figcaption>${label}</figcaption></figure>`).join('')}</main></html>`;
fs.writeFileSync('build/highlights.html',content);
const b=await chromium.launch({headless:true});
try{
 const p=await b.newPage({offline:true,viewport:{width:1770,height:2220}});
 await p.goto(pathToFileURL(path.resolve('build/highlights.html')).href);
 await p.evaluate(()=>Promise.all([...document.images].map(img=>img.decode())));
 await p.screenshot({path:'作品/校园近景.jpg',quality:95});
}finally{await b.close()}

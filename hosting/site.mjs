// 在项目根目录执行。站点与离线网页都使用同一套相机、网格及材质。
import fs from 'node:fs';
import path from 'node:path';
import {build} from 'esbuild';
import {createHash} from 'node:crypto';
import {chromium} from 'playwright';
import {gunzipSync} from 'node:zlib';
import {restoreCampus,compressGeometry} from '../src/codec.mjs';
const output='build/site';
const text=f=>fs.readFileSync(f,'utf-8');
const read=f=>fs.readFileSync(f);
const hash=blob=>createHash('sha256').update(blob).digest('hex').slice(0,16);
const cache='build/小图';
fs.mkdirSync(cache,{recursive:true});
fs.mkdirSync(output,{recursive:true});
function asset(tag,file,ext='bin'){
 const name=tag+'-'+hash(file)+'.'+ext;
 fs.writeFileSync(path.join(output,name),file);
 return name;
}
// 只做等比例下采样和发布压缩，原始贴图仍供离线版、建模和出片使用。
const br=await chromium.launch({headless:true});
try{
const converter=await br.newPage({offline:true});
async function jpeg(file,limit,quality){
 const input=read(file);
 const filename=cache+'/web-'+hash(input)+'-'+limit+'-'+quality+'.jpg';
 if(!fs.existsSync(filename)){
   const source='data:image/'+(file.endsWith('png')?'png':'jpeg')+';base64,'+input.toString('base64');
   const result=await converter.evaluate(async ([src,size,quality])=>{
     const image=new Image();image.src=src;await image.decode();
     const factor=Math.min(1,size/Math.max(image.width,image.height));
     const canvas=document.createElement('canvas');
     canvas.width=Math.round(image.width*factor);canvas.height=Math.round(image.height*factor);
     const ctx=canvas.getContext('2d',{alpha:false});ctx.imageSmoothingQuality='high';
     ctx.drawImage(image,0,0,canvas.width,canvas.height);
     return canvas.toDataURL('image/jpeg',quality/100).split(',')[1];
   },[source,limit,quality]);
   fs.writeFileSync(filename,Buffer.from(result,'base64'));
 }
 return read(filename);
}
const imageFiles=[],index=[];
for(const name of fs.readdirSync('src/textures').sort()){
 if(!name.endsWith('.jpg'))continue;
 const probe=name.startsWith('probe'),sky=['day.jpg','dusk.jpg'].includes(name);
 const file=await jpeg('src/textures/'+name,sky?2048:probe?256:768,sky?86:probe?73:81);
 imageFiles.push(file);index.push([name.slice(0,-4),file.length]);
}
const images=Buffer.concat([Buffer.from(JSON.stringify(index)+'\n'),...imageFiles]);
const data=JSON.parse(text('build/campus.json')),raw=read('build/campus.bin');
let pack;
try{
 pack=read('build/campus.packed');
 const copy=Uint8Array.from(gunzipSync(pack));
 if(!Buffer.from(restoreCampus(copy.buffer,data)).equals(raw))pack=null;
}catch{pack=null}
if(!pack){pack=compressGeometry(raw,data);fs.writeFileSync('build/campus.packed',pack)}
const views=JSON.parse(text('src/views.json')),meta=JSON.stringify([data,views]);
const parts=[];
for(let i=0;i<pack.length;i+=1800000)parts.push(asset('mesh',pack.subarray(i,i+1800000)));
const specs={parts,meta:asset('layout',meta,'json'),images:asset('surfaces',images),size:pack.length+images.length+Buffer.byteLength(meta)};
const list=[['水畔灯影','09','10'],['星巴克','39','40'],['校名墙','19','20'],['红鸟日晷','03','13'],['图书馆双拱','29','30'],['活动中心转角','25','26']];
const renders=fs.readdirSync('作品/预览');
const gallery=[];
for(const [tag,...pair] of list){
 const entry=[tag];
 for(const id of pair){
 const source='作品/预览/'+renders.find(name=>name.startsWith(id+'-'));
 if(!source.endsWith('.png'))throw Error('缺少预览图 '+id+'，请先运行 node src/snapshots.mjs 并复制预览图。');
 const file=await jpeg(source,1344,76);
 if(id==='10'){fs.writeFileSync(output+'/preview.jpg',file);entry.push('preview.jpg')}
 else entry.push(asset('photo',file,'jpg'));
 }
 gallery.push(entry);
}
const common={minify:true,write:false,bundle:true,format:'iife',target:'es2020',legalComments:'inline'};
const viewer=(await build({...common,entryPoints:['src/viewer.js']})).outputFiles[0].text;
const loader=(await build({...common,stdin:{contents:text('hosting/loader.js'),resolveDir:process.cwd()}})).outputFiles[0].text;
const licenses=[text('LICENSE'),...['three','fflate'].map(k=>text('node_modules/'+k+'/LICENSE'))].join('\n');
const outputJS='/*!\n'+licenses+'\n*/\n(()=>{const CAMPUS_FILES='+JSON.stringify(specs)+',RESTORE_BYTES='+restoreCampus.toString()+';function START_VIEWER(DATA,VIEWS,RAW,TEXTURES){'+viewer+'}\n'+loader+'})();';
const script=asset('viewer',outputJS,'js');
const share=text('hosting/online.html');
const status=text('hosting/gallery.html').replace('GALLERY_LIST',JSON.stringify(gallery));
const info='<meta name="robots" content="noindex,nofollow,noarchive"><meta property="og:title" content="漫游港科广 · 三维校园"><meta property="og:type" content="website"><meta property="og:url" content="https://jasonhuangzc.github.io/hkustgz-3d/"><meta property="og:image" content="https://jasonhuangzc.github.io/hkustgz-3d/preview.jpg"><meta property="og:description" content="从水畔灯影出发，漫游香港科技大学（广州）。非官方三维模型。"><link rel="icon" href="icon.svg">';
const filmLink='<a href="film.html" class="filmLink" aria-label="观看 30 秒校园短片夜尽天明"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3q0-1.2 1.3-.55l14.2 8.6q1.25.8 0 1.7L7.3 21.5Q6 22.25 6 21Z"/></svg>看短片<span>30 秒</span></a>';
const html=text('src/index.html')
 .replace(/<button id="pins"[^>]*><\/button>/,button=>button+filmLink)
 .replace('<!--首屏预览-->',info+'<link rel="preload" href="preview.jpg" as="image" fetchpriority="high">')
 .replace(/<div id="cover"[\s\S]*?<\/body>/,()=>status+share+'<script defer src="'+script+'" onerror="galleryFallback()"></script></body>')
 .replace('</small></aside>','<br>个人作品 © 2026 Jasonhuangzc · <a style="color:inherit" href="https://github.com/Jasonhuangzc/hkustgz-3d" target="_blank" rel="noopener">源码与模型许可</a></small></aside>');
if(!html.includes('og:url')||!html.includes(script))throw Error('页面模板与打包器不一致');
const files={'film.html':text('hosting/film.html'),'index.html':html,'share.html':text('hosting/share.html').replace('</head>',info+'</head>'),'robots.txt':'User-agent: *\nDisallow: /\n','.nojekyll':''};
for(const [name,source] of Object.entries({'qr.png':'港科广三维校园二维码.png','card.png':'港科广三维校园分享卡.png','campus.svg':'campus.svg','icon.svg':'icon.svg','cover.png':'cover.png'}))files[name]=read('hosting/'+source);
for(const [name,content] of Object.entries(files))fs.writeFileSync(output+'/'+name,content);
const manifest=[...Object.keys(files),script,specs.meta,...parts,specs.images,...gallery.flatMap(([,d,n])=>[d,n])];
// 播放页独立于三维引擎。按下播放按钮时才请求影片。
fs.mkdirSync(output+'/hosting',{recursive:true});
for(const file of ['hosting/dawn.jpg','hosting/dawn.mp4']){
  fs.copyFileSync(file,output+'/'+file);manifest.push(file);
}
if(!html.includes('class="filmLink"'))throw Error('三维页缺少影片入口');
// 对照页的图片按需读取，不进入三维首页的下载队列。
for(const [src,dest] of [['日夜对照','lighting.html'],['升级前后','compare.html']]){
 const source=text('作品/'+src+'.html').replaceAll('港科广三维校园.html','./').replaceAll('预览/','gallery/').replaceAll('上版机位/','earlier/').replaceAll('.png','.jpg');
 fs.writeFileSync(output+'/'+dest,source);
 manifest.push(dest);
}
for(const [from,to] of [['预览','gallery'],['上版机位','earlier']]){
 fs.mkdirSync(output+'/'+to,{recursive:true});
 for(const name of fs.readdirSync('作品/'+from).filter(n=>/^\d\d-.*\.(png|jpg)$/.test(n))){
   const file=await jpeg('作品/'+from+'/'+name,1344,76);
   const relative=to+'/'+name.replace('.png','.jpg');
   fs.writeFileSync(output+'/'+relative,file);manifest.push(relative);
 }
}
fs.writeFileSync('build/site-files.json',JSON.stringify(manifest,null,2));
console.log('首页、首图、脚本、网格、贴图字节',Buffer.byteLength(html),read(output+'/preview.jpg').length,Buffer.byteLength(outputJS),pack.length,images.length);
}finally{await br.close()}

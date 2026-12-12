import {textureData} from './textureData.mjs';
/* 从同一场景逐帧渲染，摄影机按米制空间内插。 */
import fs from 'node:fs';
import {chromium} from 'playwright';
import {build} from 'esbuild';
import {spawnSync} from 'node:child_process';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
const shots=[
  [[385,442,8,512,37,-26],[385,455,8,427,31,-8]],
  [[385,800,5.28,69,4,-5],[385,800,4.88,57,1.25,0]],
  [[385,829,1.88,16.32,1.1,-6],[385,829,1.89,13.09,.6,1]],
  [[395,772.8,1.04,6.72,4,-17],[395,772.8,1.07,5.45,2,-7]],
  [[385,655,4.96,30,4,-11],[385,655,4.86,26.25,1.3,2]],
  [[383.8,667.25,1.09,6.97,2.9,-12],[386,667.25,1.08,5.91,1.3,7]],
  [[380,455,-0.26,2.37,9,147],[380,455,-0.25,1.95,8,153]],
  [[389.5,395.45,.4,9.75,8.45,173],[389.5,395.45,.47,7.86,7.3,166]],
  [[385,582,11.31,88.4,-6.84,-179.12],[385,582,11.56,85.32,-7.21,-178.06]],
  [[678,578,7.97,42,-8.62,137.9],[678,578,7.57,38.3,-8.97,132.6]],
  [[384,321,9,138,17,0],[384,302,10,100,13,0]],
  [[416,578.5,2.14,10.1,-1.7,-18],[416,578.5,2.03,8.7,-2.2,-14]],
  [[383,123,6.26,41.9,-6.24,-2.6],[383,123,5.54,35.65,-6.14,1.6]],
  [[1100,470,7.14,25.4,-11.1,-14.3],[1099,470,6.58,21.1,-12.7,-10.3]],
  [[385,454,9,390,26,8],[385,448,8,533,35,-8]]
];
const check=process.argv.includes('--check'),width=check?768:1920;
const fps=30,frames=90,count=shots.length*frames;
const read=f=>fs.readFileSync(f,'utf8');
const main=read('src/viewer.js').split('// 开始交互显示')[0];
const code=main.replace("let r=d>490?750:d>225?360:d>106?205:d>42?102:d>12?54:24;","let r=window.range||750;")+`
window.sceneReady=ready;let activeShot=-1;
window.frameAt=(val,k,n)=>{
 window.range=[475,132,74,43,64,52,43,43,138,62,175,32,104,89,580][k];
 const [x,y,z,d,e,a]=val;
 controls.enabled=false;
 const target=v3(x,y,z);
 let el=e*Math.PI/180,az=a*Math.PI/180;
 controls.target.copy(target);
 camera.position.set(Math.sin(az)*Math.cos(el)*d,Math.sin(el)*d,Math.cos(az)*Math.cos(el)*d).add(target);
 camera.lookAt(target);
 camera.fov=k===8?51:k===9?47:k===11?45:38;
 waterTime.value=(90*k+n)/30;
 if(k!==activeShot){setEvening(k>8,true);shadowAt(true);activeShot=k}
 if(k===8){night.value=T.MathUtils.smoothstep(n,7,81);updateLighting()}
 draw();
 return renderer.domElement.toDataURL('image/jpeg',.965).split(',')[1];
};`;
const out=await build({stdin:{contents:code,resolveDir:path.resolve('src')},bundle:true,write:false,minify:true,format:'iife',target:'es2020'});
const script=textureData()+'const DATA='+read('build/campus.json')+',VIEWS='+read('src/views.json')+',ASSET="'+fs.readFileSync('build/campus.gz').toString('base64')+'";'+out.outputFiles[0].text.replaceAll('</script','<\\/script');
fs.writeFileSync('build/film.html',read('src/index.html').replace('/*APP*/',()=>script));
const browser=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=metal']});
const dir='build/漫游逐帧';
const frameFile=n=>path.join(dir,String(n).padStart(4,'0')+'.jpg');
if(!check)fs.mkdirSync(dir,{recursive:true});
try{
 const p=await browser.newPage({viewport:{width,height:width*9/16}});
 p.setDefaultTimeout(90000);
 p.on('pageerror',m=>console.log(m));p.on('console',m=>{if(m.type()==='error')console.log(m.text())});
 await p.goto(pathToFileURL(path.resolve('build/film.html')).href);
 await p.evaluate(()=>window.sceneReady.then(()=>true));
 for(let k=0;k<shots.length;k++){
   const [from,to]=shots[k];
   for(let n=0;n<frames;n+=check?frames-1:1){
     const dest=frameFile(k*frames+n);
     if(!check&&process.argv.includes('--resume')&&fs.existsSync(dest))continue;
     const t=n/(frames-1),v=t*.65+.35*t*t*(3-2*t);
     const vec=from.map((x,j)=>x+(to[j]-x)*v);
     const buffer=Buffer.from(await p.evaluate(([vec,k,n])=>window.frameAt(vec,k,n),[vec,k,n]),'base64');
     if(check)fs.writeFileSync('build/shot'+k+'_'+n+'.jpg',buffer);
     else {
       if(buffer.length<(check?2500:17000)||buffer.readUInt16BE(0)!==0xffd8)throw Error('画面输出异常 '+dest);
       fs.writeFileSync(dest+'.tmp',buffer);fs.renameSync(dest+'.tmp',dest);
     }
     if(n%24===0)console.log(new Date().toLocaleTimeString(),k+1,n);
   }
 }
}finally{await browser.close()}
if(!check&&!process.argv.includes('--frames-only')){
 const run=spawnSync(read('build/ffmpegpath').trim(),['-loglevel','error','-y','-threads','1','-framerate',String(fps),'-start_number','0','-i',dir+'/%04d.jpg','-an','-frames:v',String(count),'-filter_threads','1','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,fade=t=in:d=0.42,fade=t=out:st='+(count/fps-.65)+':d=0.65','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','2','-preset','veryfast','-tune','zerolatency','-crf','17','-maxrate','22M','-bufsize','25M','-movflags','+faststart','build/港科广漫游.mp4'],{stdio:'inherit'});
 if(run.status!==0)throw Error('编码异常 '+run.status);
 fs.renameSync('build/港科广漫游.mp4','作品/港科广漫游.mp4');
}

// 《港科广 · 夜尽天明》独立剪辑。机位数值为校园平面坐标、焦点高度、距离、仰角、方位角。
import {textureData} from './textureData.mjs';
import fs from 'node:fs';
import {chromium} from 'playwright';
import {build} from 'esbuild';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const dir='build/dawn';
fs.mkdirSync(dir+'/frames',{recursive:true});fs.mkdirSync(dir+'/stills',{recursive:true});
const check=process.argv.includes('--check'),fps=30,width=check?864:2304;
const read=f=>fs.readFileSync(f,'utf8');
const mix=(a,b,t)=>a+(b-a)*t;
const smooth=t=>t*t*(3-2*t);
const cuts=[
 // 时长按帧计算。镜头内轻微加减速，在运动中切镜。
 ['图书馆 · 双拱夜航',90,103,39,[383.4,123,6.32,44.5,-6.13,-6.4],[383,123,5.82,35.6,-6.74,1.3]],
 ['活动中心 · 金色幕墙',75,72,42,[678,578,7.28,41.95,-7.5,137.9],[678,578,7.99,37.9,-9.62,132.5]],
 ['中央河道 · 曲岸',72,182,38,[386,311,9,143,29,14],[384,308,9.1,108,19,2]],
 ['天井 · 环灯',69,74,51,[385.75,330.7,3.53,28.5,-3.83,2.4],[385.8,330.7,5.2,21.6,-9,1]],
 ['行政楼 · 第一束光',156,148,51,[385,582,10.94,89.9,-6.48,-178.08],[385,582,11.62,84.65,-6.88,-179.55]],
 ['河心 · 黑天鹅',90,38,36,[379.52,454.88,-.244,2.39,10.6,143.5],[380.48,455.12,-.215,1.995,6.3,154.5]],
 ['浮雕 · 晨光',60,49,29,[382.15,667.25,.998,6.12,6.3,-22],[386,667.25,1.07,5.31,2.4,-8]],
 ['红鸟 · 日晷',93,77,39,[385,655,4.9,29.85,1.6,-17.1],[385,655,4.85,25.52,5.95,2.4]],
 ['南门 · 校名墙',75,73,37,[385,829,1.87,16.57,.91,-9.6],[385,829,1.88,13.32,.5,1.15]],
 ['中轴 · 云上校园',120,448,29,[385,565,8.3,228,23.5,9.6],[385,524,8,370,31.2,.45]]
];
let cursor=0;
const shots=cuts.map(([name,len,range,fov,a,b],k)=>{
 const first=cursor;cursor+=len;
 const poses=Array.from({length:len},(_,n)=>{
   const t=n/(len-1),u=mix(t,smooth(t),k===9?.63:.36);
   const pos=a.map((x,j)=>mix(x,b[j],u));
   if(k===4){pos[2]+=.23*Math.sin(Math.PI*t);pos[4]-=.156*Math.sin(Math.PI*t)}
   if(k===7)pos[4]-=1.2*Math.sin(Math.PI*t);
   return pos;
 });
 return {name,len,first,range,fov,poses};
});
if(cursor!==fps*30)throw Error('片长不符');
fs.writeFileSync(dir+'/paths.json',JSON.stringify(shots));
if(process.argv.includes('--plan'))process.exit();
const base=read('src/viewer.js').split('// 开始交互显示')[0];
const cinemaSky=`
 float reveal=smoothstep(.04,.50,filmClock);
 float warmth=smoothstep(.32,.6,filmClock)*(1.-smoothstep(.61,.86,filmClock));
 float horizon=exp(-5.7*t);
 vec3 midnight=evening*vec3(.095,.185,.318)+vec3(.0006,.0021,.008);
 vec3 pre=mix(midnight,evening,reveal);
 vec3 morning=mix(vec3(1.03,.545,.297),vec3(.068,.187,.426),smoothstep(.0,.39,t));
 morning+=vec3(.31,.19,.119)*pow(cloud.r,2.8)*(.25+.75*horizon);
 vec3 direction=normalize(vec3(-.093,mix(-.12,.26,smoothstep(.415,.745,filmClock)),1.));
 float ds=max(0.,dot(v,direction));
 vec3 wideGlow=vec3(.74,.34,.10)*pow(ds,44.)+vec3(1.14,.72,.29)*pow(ds,468.);
 vec3 arc=vec3(4.,3.3,2.3)*smoothstep(.999942,.999984,ds);
 vec3 hue=mix(pre,blue,smoothstep(.40,.76,filmClock));
 return mix(hue,morning,warmth*.76)+warmth*(wideGlow+arc);
`;
const plugin={name:'cinema',setup(b){
 b.onLoad({filter:/realism\.js$/},args=>({contents:read(args.path)
   .replace('export const images={','export const filmClock={value:0};export const images={filmClock,')
   .replace('uniform sampler2D day,dusk;','uniform sampler2D day,dusk;uniform float filmClock;')
   .replace('return mix(blue,evening,night);',cinemaSky)
   .replace('uv+vec2(.204,0.)','uv+vec2(.204+.019*(filmClock-.68),0.)')
   .replace('uv+vec2(.26,0.)','uv+vec2(.26+.014*(filmClock-.34),0.)'),loader:'js'}));
 b.onLoad({filter:/illumination\.js$/},args=>({contents:read(args.path).replace('const wakes={','export const wakes={'),loader:'js'}));
}};
const main=base.replace("if(!obj.visible)continue;","if(window.quietArch&&obj.name.startsWith('@行人'))obj.visible=false;if(!obj.visible)continue;").replace("let r=d>490?750:d>225?360:d>106?205:d>42?102:d>12?54:24;","let r=window.range||480;")
 .replace('if(!wavesOnly&&!tiled)visibleDetails();','if(window.lockLOD!==window.shotID){visibleDetails();window.lockLOD=window.shotID}')
 .replace('float coc=(1.-smoothstep(4.7,8.,focus))','float coc=(1.-smoothstep(4.7,9.,focus))')
 .replace('dims.y*.0062','dims.y*.0057')
 .replace('vec3(1.,1.016,1.052)','vec3(1.018,1.016,1.028)')
 .replace('(.009+.002*night)','(.006+.001*night)')
 .replace('1.043-.303*dot','1.049-.394*dot');
const code=main+`
import {filmClock} from './realism.js';
import {wakes} from './illumination.js';
window.sceneReady=ready;
let active=-1;
const flocks=DATA.wakes.slice(0,3).map((wake,i)=>scene.children.filter(o=>o.name.endsWith('黑天鹅 '+(i+1))));
function swim(i,shift,bob){
 const wake=DATA.wakes[i],dx=Math.cos(wake[2])*shift,dz=Math.sin(wake[2])*shift;
 for(const ob of flocks[i])ob.position.set(dx,bob,dz);
 wakes.value[i*4]=wake[0]+dx;wakes.value[i*4+1]=wake[1]+dz;
}
const smooth=T.MathUtils.smoothstep;
window.frameAt=({k,n,range,fov,frame,pose,u})=>{
 const [x,y,z,d,e,a]=pose;
 window.range=range;window.shotID=k;window.quietArch=k===0;
 controls.enabled=false;
 const target=v3(x,y,z);
 const el=T.MathUtils.degToRad(e),az=T.MathUtils.degToRad(a);
 controls.target.copy(target);
 camera.position.set(Math.sin(az)*Math.cos(el)*d,Math.sin(el)*d,Math.cos(az)*Math.cos(el)*d).add(target);
 camera.lookAt(target);camera.fov=fov;
 const phase=[.012+.035*u,.05+.04*u,.10+.055*u,.16+.09*u,.25+.48*u,.73+.036*u,.776+.04*u,.82+.053*u,.88+.034*u,.92+.08*u][k];
 filmClock.value=phase;
 night.value=1-smooth(phase,.426,.689);
 const warm=smooth(phase,.394,.62)*(1-smooth(phase,.638,.898));
 waterTime.value=frame/30*.89+2.8;
 if(active!==k){active=k;shadowAt(true)}
 updateLighting();
 hemi.color.lerp(new T.Color(0xffddc5),warm*.44);
 sun.color.lerp(new T.Color(0xffbd76),warm*.91);
 sun.intensity*=1-.21*warm;
 scene.fog.color.lerp(new T.Color(0xfac39e),warm*.65);
 if(k===4||k===5){
   const sec=(frame-462)/30;
   swim(0,sec*.221-.331,.005*Math.sin(sec*2.63));
   swim(1,sec*.115,.004*Math.sin(sec*2.2+.56));
   swim(2,sec*.157,.006*Math.cos(sec*2.42));
   renderer.shadowMap.needsUpdate=true;
 }else if(k===6&&n===0)for(let i=0;i<3;i++)swim(i,0,0);
 draw();
 return renderer.domElement.toDataURL('image/jpeg',.965).split(',')[1];
};`;
const bundle=await build({stdin:{contents:code,resolveDir:path.resolve('src')},plugins:[plugin],bundle:true,write:false,minify:true,format:'iife',target:'es2020'});
const script=textureData()+'const DATA='+read('build/campus.json')+',VIEWS='+read('src/views.json')+',ASSET="'+fs.readFileSync('build/campus.gz').toString('base64')+'";'+bundle.outputFiles[0].text.replaceAll('</script','<\\/script');
const file=path.resolve(dir,check?'check.html':'record.html');
fs.writeFileSync(file,read('src/index.html').replace('/*APP*/',()=>script));
const browser=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=metal']});
const errors=[];
try{
 const p=await browser.newPage({viewport:{width,height:width*9/16}});
 p.setDefaultTimeout(120000);
 p.on('pageerror',m=>errors.push(m.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,1800))});
 await p.goto(pathToFileURL(file).href);
 await p.evaluate(()=>window.sceneReady.then(()=>true));
 for(const [k,{name,first,len,range,fov,poses}] of shots.entries()){
   if(process.env.CUTS&&!process.env.CUTS.split(',').includes(String(k)))continue;
   const indices=check?[0,...(k===4?[47,77,103,120,138]:[Math.floor(len/2)]),len-1]:poses.map((_,i)=>i);
   for(const n of indices){
     const frame=first+n,u=n/(len-1);
     const dest=check?dir+'/stills/'+k+'-'+n+'.jpg':dir+'/frames/'+String(frame).padStart(4,'0')+'.jpg';
     if(!check&&process.argv.includes('--resume')&&fs.existsSync(dest))continue;
     const jpeg=await p.evaluate(params=>window.frameAt(params),{k,n,range,fov,frame,pose:poses[n],u});
     const bytes=Buffer.from(jpeg,'base64');
     if(errors.length)throw Error(errors.join('\n'));
     if(bytes.length<(check?1800:11700)||bytes.readUInt16BE(0)!==0xffd8)throw Error('画面异常 '+dest);
     fs.writeFileSync(dest+'.part',bytes);fs.renameSync(dest+'.part',dest);
     if(n%30===0||n===len-1)console.log(new Date().toLocaleTimeString(),name,frame);
   }
 }
}finally{await browser.close()}

// 在校内四处采集日夜六面反射，不采集页面、天空以外的照片或外部请求。
import fs from 'node:fs';
import {chromium} from 'playwright';
import {build} from 'esbuild';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
import {textureData} from './textureData.mjs';
const read=f=>fs.readFileSync(f,'utf8');
const base=read('src/viewer.js').split('// 开始交互显示')[0];
const code=base.replace('1.043-.303*dot(lens,lens)','1.0')+`
// 立方体贴图的第一行是负方向。仅翻转最终输出，不改场景的上下和水面坐标。
post.vertexShader=post.vertexShader.replace('v=uv;','v=vec2(uv.x,1.-uv.y);');
window.sceneReady=ready;
const normal=[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]];
window.capture=(place,i,j)=>{
 const position=v3(...place);
 camera.position.copy(position);
 controls.target.copy(position).add(new T.Vector3(0,0,-48));
 camera.up.set(0,0,0);
 if(j===2||j===3)camera.up.z=j===2?1:-1;else camera.up.y=-1;
 camera.fov=90;camera.aspect=1;camera.near=.74;camera.far=7300;
 camera.lookAt(position.clone().add(new T.Vector3(...normal[j])));
 camera.updateProjectionMatrix();sky.position.copy(position);
 if(!j){
   setEvening(!!i,true);
   controls.target.copy(position);shadowAt(true);
   reflectWater(renderer,scene,camera,622,sky,floor);
 }
 scene.fog.density=.00141;
 post.uniforms.focus.value=110.;
 renderer.setRenderTarget(rt);renderer.render(scene,camera);
 if(i){renderer.setRenderTarget(glowRT);renderer.render(glowScene,postCamera)}
 renderer.setRenderTarget(null);renderer.render(postScene,postCamera);
 return renderer.domElement.toDataURL('image/jpeg',.89).split(',')[1];
};`;
const out=await build({stdin:{contents:code,resolveDir:path.resolve('src')},bundle:true,write:false,minify:true,format:'iife',target:'es2020'});
const script=textureData(false)+'const DATA='+read('build/campus.json')+',VIEWS='+read('src/views.json')+',ASSET="'+fs.readFileSync('build/campus.gz').toString('base64')+'";'+out.outputFiles[0].text.replaceAll('</script','<\\/script');
fs.writeFileSync('build/取景.html',read('src/index.html').replace('/*APP*/',()=>script));
const browser=await chromium.launch({headless:true,args:['--enable-unsafe-swiftshader','--use-angle=metal']});
try{
 const p=await browser.newPage({offline:true,viewport:{width:512,height:512}});
 const errors=[];
 p.on('pageerror',m=>errors.push(m.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
 await p.goto(pathToFileURL(path.resolve('build/取景.html')).href,{timeout:90000});
 await p.evaluate(()=>window.sceneReady.then(()=>true));
 for(const [key,point] of Object.entries({water:[380,419,5.2],campus:[385,713,5.2],court:[708,556,5.2],north:[381,191,5.2]})){
   for(let i=0;i<2;i++)for(let j=0;j<6;j++){
     const buffer=Buffer.from(await p.evaluate(a=>window.capture(...a),[point,i,j]),'base64');
     if(errors.length)throw Error(errors[0]);
     if(buffer.length<2400)throw Error('反射图为空 '+key+i+j);
     fs.writeFileSync('src/textures/probe'+key+i+j+'.jpg',buffer);
   }
   console.log(key);
 }
}finally{await browser.close()}

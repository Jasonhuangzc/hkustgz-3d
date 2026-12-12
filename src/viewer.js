import {ready} from './realism.js';
import {night,waterTime,skyMaterial,river,softenHorizon,reflectWater,classify} from './illumination.js';
import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {gunzipSync} from 'fflate';
const $=s=>document.getElementById(s), $$=s=>[...document.querySelectorAll(s)];
const icons={
 sun:'M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5',
 moon:'M20.8 14a9 9 0 0 1-10.7-11 9.2 9.2 0 1 0 10.7 11Z',
 search:'M17 17l4 4 M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0',
 pin:'M20 10c0 5-8 12-8 12s-8-7-8-12a8 8 0 1 1 16 0M15 10a3 3 0 1 0-6 0 3 3 0 1 0 6 0',
 close:'M6 6l12 12m0-12L6 18',frame:'M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5',
 plus:'M4 12h16m-8-8v16',minus:'M4 12h16',left:'M15 5l-7 7 7 7',right:'M9 5l7 7-7 7',
 down:'M6 9l6 6 6-6',map:'M2.5 5l6-2.5 7 2.5 6-2.5V19l-6 2.5-7-2.5-6 2.5ZM8.5 3v16m7 2V5',
 home:'M3 11l9-8 9 8v10h-6v-7H9v7H3z',
 top:'M12 3L2 8l10 5 10-5zM2 12l10 5 10-5M2 16l10 5 10-5',
 help:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M9.4 9a2.7 2.7 0 1 1 4 2.5q-1.4.8-1.4 2.1M12 17v.1',
 camera:'M3 6h4l2-3h6l2 3h4a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1 M16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
 play:'M6 4q0-1 1-.5l13 8q1 .5 0 1l-13 8q-1 .5-1-.5Z',pause:'M6 4h3v16H6zM15 4h3v16h-3z',
};
function icon(name){return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+icons[name]+'" '+(['play','pause'].includes(name)?'fill="currentColor"':'')+'/></svg>'}
$$('[data-icon]').forEach(b=>{b.innerHTML=icon(b.dataset.icon)+b.innerHTML;if(b.title)b.setAttribute('aria-label',b.title)});
const online=typeof RAW!=='undefined',compact=online&&(innerWidth<780||navigator.deviceMemory<=4);
const renderer=new T.WebGLRenderer({canvas:$('scene'),antialias:false,alpha:false,powerPreference:'high-performance',preserveDrawingBuffer:false});
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true;
const scene=new T.Scene(), camera=new T.PerspectiveCamera(38,1,.7,3900),controls=new OrbitControls(camera,renderer.domElement);
controls.enableDamping=true;controls.dampingFactor=.16;controls.minDistance=1.16;
controls.maxDistance=4400;controls.minPolarAngle=.0002;controls.maxPolarAngle=Math.PI*.497;controls.screenSpacePanning=false;
controls.zoomToCursor=true;controls.zoomSpeed=1.05;controls.rotateSpeed=.72;
scene.fog=new T.FogExp2(0xd7e8ed,.00031);
const hemi=new T.HemisphereLight(0xeaf5ff,0xe6ceb1,1.89);scene.add(hemi);
const sun=new T.DirectionalLight(0xfff1d6,2.1);scene.add(sun,sun.target);
sun.castShadow=true;sun.shadow.mapSize.setScalar(Math.min(renderer.capabilities.maxTextureSize,compact?1536:online?2560:4096));
sun.shadow.normalBias=.067;sun.shadow.bias=-.000063;sun.shadow.radius=2;
const sky=new T.Mesh(new T.SphereGeometry(6600,48,32),skyMaterial);sky.renderOrder=-2;scene.add(sky);
const floor=new T.Mesh(new T.PlaneGeometry(10000,10000),new T.MeshLambertMaterial({color:0xdbdeda}));
floor.rotation.x=-Math.PI/2;floor.position.y=-15.4;floor.receiveShadow=true;softenHorizon(floor);scene.add(floor);
hemi.layers.enable(1);sun.layers.enable(1);
function decodeOffline(){
 const str=atob(ASSET), bytes=new Uint8Array(str.length);
 for(let i=0;i<str.length;i++)bytes[i]=str.charCodeAt(i);
 const buf=gunzipSync(bytes).buffer;
 return typeof RESTORE==='function'?RESTORE(buf,DATA):buf;
}
const binary=online?RAW:decodeOffline();
const lod=[],prototypes=new Map(),sight=new T.Vector3(),treePos=new T.Vector3();
// 切换整棵树的细节，避免只剩树干。屏幕前方的枝叶与树干同时避让。
function visibleDetails(){
 const eye=camera.position, length=sight.subVectors(controls.target,eye).length();
 sight.normalize();
 for(const {obj,range,full,far,matrices,ts} of lod){
   const sphere=obj.isInstancedMesh?obj.boundingSphere:obj.geometry.boundingSphere;
   const d=eye.distanceTo(sphere.center)-sphere.radius;
   obj.visible=d<range;
   if(!obj.visible)continue;
   if(far)obj.geometry=d<(compact?48:91)?full:far;
   if(!matrices)continue;
   let n=0;
   for(let i=0;i<ts.length;i++){
     const [,x,y,z,scale]=ts[i];
     treePos.set(x,z+scale*4.6,-y).sub(eye);
     const depth=treePos.dot(sight);
     if(depth>-3 && depth<Math.min(length*.72,21) &&
         treePos.lengthSq()-depth*depth<(scale*3.2+Math.max(0,depth)*.11)**2)continue;
     if(n!==i||obj.trimmed)obj.instanceMatrix.array.set(matrices.subarray(i*16,i*16+16),n*16);
     n++;
   }
   if(n!==ts.length||obj.trimmed)obj.instanceMatrix.needsUpdate=true;
   obj.trimmed=n!==ts.length;obj.count=n;
 }
}
const pickable=[];
const v3=(x,y,z)=>new T.Vector3((x-775)*.56,z,(y-230)*.56);
const tmp=new T.Color();
function geom(parts,hi=false){
 let n=0,l=0;
 for(const [k,nv,ni] of parts){n+=nv;l+=ni}
 let p=new Float32Array(n*3),c=hi?new Float32Array(n*3):new Uint8Array(n*3),idx=new (n>=65536?Uint32Array:Uint16Array)(l);
 const g=new T.BufferGeometry();
 let j=0,t=0;
 for(const [key,nv,ni,off] of parts){
   const pos=new Int32Array(binary,off,nv*3),ind=new (nv>=65536?Uint32Array:Uint16Array)(binary,off+nv*12,ni);
   tmp.set('#'+(DATA.palettes[key]?.[0]||key).slice(-6));
   for(let k=0;k<nv;k++){
     let a=k*3,b=(j+k)*3;
     p[b]=pos[a]*.001;p[b+1]=pos[a+2]*.001;p[b+2]=-pos[a+1]*.001;
     if(hi){c[b]=tmp.r;c[b+1]=tmp.g;c[b+2]=tmp.b;continue}
     c[b]=Math.round(tmp.r*255);c[b+1]=Math.round(tmp.g*255);c[b+2]=Math.round(tmp.b*255);
   }
   for(let k=0;k<ni;k++)idx[t++]=j+ind[k];
   j+=nv;
 }
 g.setIndex(new T.BufferAttribute(idx,1));
 g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('color',new T.BufferAttribute(c,3,!hi));g.computeVertexNormals();g.computeBoundingSphere();
 return g;
}
for(const ob of DATA.objects){
 if(ob.name.startsWith('@')){
   const human=ob.name.startsWith('@行人');
   // 树木和行人按模板复用网格，只绘制进入视锥的片区。
   const chunks=new Map(),dummy=new T.Object3D();
   const sections=new Map();
   for(const part of ob.m){
     const mat=classify(part[0],ob);
     if(!sections.has(mat))sections.set(mat,[]);
     sections.get(mat).push(part);
   }
   const shared=[...sections].map(([mat,parts])=>[mat,geom(parts,human)]);
   prototypes.set(ob.name,new Map(shared));
   for(const t of (human?DATA.people:DATA.trees)){
     if(t[0]!==ob.name)continue;
     const tile=Math.floor(t[1]/155)+'/'+Math.floor(t[2]/155);
     if(!chunks.has(tile))chunks.set(tile,[]);
     chunks.get(tile).push(t);
   }
   for(const [mat,g] of shared)for(const ts of chunks.values()){
     const im=new T.InstancedMesh(g,mat,ts.length);
     ts.forEach(([,x,y,z,s,a],i)=>{dummy.position.set(x,z,-y);dummy.scale.setScalar(s);dummy.rotation.y=-a;dummy.updateMatrix();im.setMatrixAt(i,dummy.matrix)});
     im.computeBoundingSphere();im.castShadow=im.receiveShadow=true;im.name=ob.name;scene.add(im);
     const bush=ob.name.startsWith('@矮');
     const far=/^@[榕樟黄花杉矮][23]$/.test(ob.name)?prototypes.get(ob.name.slice(0,-1)+(+ob.name.slice(-1)-2))?.get(mat):null;
     const range=human?111:bush?(/^@矮[草花莎]/.test(ob.name)?67:159):Infinity;
     lod.push({obj:im,range,full:g,far,ts,matrices:human||bush?null:im.instanceMatrix.array.slice()});
   }
   continue;
 }
 const groups=new Map();
 for(const part of ob.m){
   const mat=classify(part[0],ob);
   if(!groups.has(mat))groups.set(mat,[]);groups.get(mat).push(part);
 }
 for(const [mat,parts] of groups){
   const mesh=new T.Mesh(geom(parts,ob.name.includes("黑天鹅")),mat);mesh.name=ob.name;
   if(mat===river)mesh.layers.enable(1);
   mesh.castShadow=mesh.receiveShadow=true;scene.add(mesh);pickable.push(mesh);
   if(ob.name.includes('黑天鹅')||ob.name.includes('科技史石刻'))lod.push({obj:mesh,range:145});
 }
}
let dirty=true,fly=null,tour=false,current=0,last=0,nextView=0,visiblePins=false;
let evening=false,changing=null;
function updateLighting(){
 const u=night.value;
 hemi.intensity=1.3-.952*u;
 hemi.color.set(0xd8ecff).lerp(new T.Color(0x749cfa),u);
 hemi.groundColor.set(0xd3c7ba).lerp(new T.Color(0x525984),u);
 sun.color.set(0xfff1da).lerp(new T.Color(0x90b4ff),u);
 sun.intensity=3.61-3.421*u;
 floor.material.color.set(0xcedad9).lerp(new T.Color(0x31486a),u);
 scene.fog.color.set(0xc3daec).lerp(new T.Color(0x152c56),u);
 shadowAt();dirty=true;
}
function setEvening(enabled,instant=false){
 evening=enabled;
 document.body.classList.toggle('night',evening);
 $$('#clock button').forEach((b,i)=>b.setAttribute('aria-pressed',i===Number(enabled)));
 if(instant||matchMedia('(prefers-reduced-motion: reduce)').matches){
   changing=null;night.value=+enabled;updateLighting();
 }else changing={from:night.value,start:performance.now(),to:+enabled};
}
$$('#clock button').forEach((b,i)=>b.onclick=()=>setEvening(i===1));
const shadowCenter=new T.Vector3(1e4,0,0);let shadowRange=0;
function shadowAt(force=false){
 let d=camera.position.distanceTo(controls.target);
 let r=d>490?750:d>225?360:d>106?205:d>42?102:d>12?54:24;
 const cent=r>500?new T.Vector3(0,4,0):controls.target.clone();
 if(!force && shadowRange===r && shadowCenter.distanceTo(cent)<r*.25)return;
 shadowCenter.copy(cent);shadowRange=r;
 sun.target.position.copy(cent);sun.position.copy(cent).add(new T.Vector3(-.78,1.09,.61).normalize().multiplyScalar(1300));
 const sc=sun.shadow.camera;
 Object.assign(sc,{left:-r,right:r,top:r,bottom:-r,near:70,far:2600});sc.updateProjectionMatrix();
 sun.shadow.normalBias=.008+r/4100;sun.shadow.bias=-(.000009+r*.000000088);
 renderer.shadowMap.needsUpdate=true;
}
const rt=new T.WebGLRenderTarget(1,1,{type:renderer.extensions.has('EXT_color_buffer_float')?T.HalfFloatType:T.UnsignedByteType,depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType),samples:compact?0:online||innerWidth<680?2:4});
// 降采样保留高亮区域，再对多级纹理采样，避免整幅画面泛白
const glowRT=new T.WebGLRenderTarget(1,1,{type:rt.texture.type,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
const glowScene=new T.Scene();
const threshold=new T.ShaderMaterial({
 uniforms:{tex:{value:rt.texture}},
 vertexShader:'varying vec2 v; void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`varying vec2 v;uniform sampler2D tex;
 void main(){
  vec2 dx=vec2(1.)/vec2(textureSize(tex,0))*.76;
  vec3 a=vec3(0.);
  for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){
   vec3 c=texture2D(tex,v+vec2(x,y)*dx).rgb;
   a+=min(vec3(2.28),max(c-.51,0.));
  }
  gl_FragColor=vec4(a/9.,1.);
 }`
});
glowScene.add(new T.Mesh(new T.PlaneGeometry(2,2),threshold));
const postScene=new T.Scene(),postCamera=new T.OrthographicCamera(-1,1,1,-1,0,1);
const post=new T.ShaderMaterial({
 uniforms:{night,focus:{value:0},crop:{value:new T.Vector4(0,0,1,1)},glow:{value:glowRT.texture},frame:{value:rt.texture},depthT:{value:rt.depthTexture},iv:{value:camera.projectionMatrixInverse},dims:{value:new T.Vector2()},isMoving:{value:false}},
 vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`uniform float night;uniform sampler2D glow,frame,depthT;
 vec3 haze(vec2 uv,float lod){
  vec2 delta=exp2(lod)*.8/vec2(textureSize(glow,0));
  return (textureLod(glow,uv+delta,lod).rgb+textureLod(glow,uv-delta,lod).rgb+textureLod(glow,uv+delta*vec2(-1.,1.),lod).rgb+textureLod(glow,uv+delta*vec2(1.,-1.),lod).rgb+2.*textureLod(glow,uv,lod).rgb)/6.;
 }
 uniform mat4 iv;uniform vec2 dims;uniform bool isMoving;uniform vec4 crop;uniform float focus;
 varying vec2 v;
 vec3 unp(vec2 p){vec4 q=iv*vec4(2.*p-1.,texture2D(depthT,p).x*2.-1.,1.);return q.xyz/q.w;}
 void main(){
   vec3 col=texture2D(frame,v).rgb;vec3 p=unp(v);
   vec3 n=normalize(cross(dFdx(p),dFdy(p)));
   float ao=0.;
   if(p.z> -2050. && p.z< -.12 && abs(n.z)>.015){
     float radius=clamp(.016*-p.z,.26,4.2);
     float px=clamp(radius*dims.y/(-p.z*.67*crop.w),6.,35.);
     float u=fract(52.982*fract(dot(gl_FragCoord.xy+crop.xy*dims/crop.zw,vec2(.06711,.00584))))*6.283;
     float sn=sin(u),cs=cos(u);vec2 dir=vec2(cs,sn);
     for(int i=0;i<16;i++){
       float r=(float(i)+.5)/16.;
       vec2 uv=v+dir*(1.2+px*r*r)/dims;
       vec3 q=unp(uv)-p;float l=length(q);
       ao+=max(0.,dot(n,q)/max(.0001,l)-.12)*(1.-smoothstep(0.,radius*2.3,l));
       dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
     }
   }
   // 散焦只作用于贴水特写和人物。拒绝前景溢色，焦内保留羽毛和衣服纹理。
   float coc=(1.-smoothstep(4.7,8.,focus))*smoothstep(.11,.91,abs(1.-focus/max(.05,-p.z)));
   if(coc>.012){
      vec2 d=vec2(1.,0.);
      vec3 sum=col;
      float wt=1.;
      for(int i=0;i<20;i++){
        d=mat2(-.73737,.67549,-.67549,-.73737)*d;
        vec2 tc=v+d*(coc*sqrt((float(i)+.5)/20.)*dims.y*.0062/crop.w)/dims;
        float z=-unp(tc).z;
        float accept=smoothstep(.71,1.03,z/focus);
        sum+=accept*texture2D(frame,tc).rgb;wt+=accept;
      }
      col=sum/wt;
   }
   col*=1.-min(.51,ao*.103)*(1.-coc);
   vec2 lens=crop.xy+v*crop.zw-.5;
   col*=1.043-.303*dot(lens,lens);
   if(night>.001)col+=night*(.19*haze(v,0.)+.22*haze(v,1.5)+.211*haze(v,3.)+.152*haze(v,4.5));
   col*=mix(vec3(1.015,1.016,1.02),vec3(1.,1.016,1.052),night);
   float luma=dot(col,vec3(.2126,.7152,.0722));
   col=mix(vec3(luma),col,1.044+.016*night);
   col+=vec3(.0024,.0047,.006)*(1.-night)*exp(-luma*17.);
   col+=night*vec3(.0016,.0029,.0048)*exp(-luma*9.);
   vec3 above=max(col-.49,0.);
   col=min(col,vec3(.49))+.51*above/(above+.51);
   col=pow(max(vec3(0.),col),vec3(mix(1.062,1.034,night)));
   float grain=fract(52.982*fract(dot(floor(v*dims+crop.xy*dims/crop.zw),vec2(.06711,.00584))));
   col+=sqrt(col)*(.009+.002*night)*(grain-.5);
   gl_FragColor=vec4(col,1.);
   #include <colorspace_fragment>
 }`
});
postScene.add(new T.Mesh(new T.PlaneGeometry(2,2),post));
function draw(wavesOnly=false,tiled=false){
 const dist=camera.position.distanceTo(controls.target);
 post.uniforms.focus.value=dist;
 scene.fog.density=.00083*Math.min(1,496/dist);// 竖屏广角下，画面下沿比目标点离相机更近，近裁切面不能切开脚下的水面。
 const closeToWater=camera.fov>60&&camera.position.y<3.5;
 camera.near=Math.max(.14,Math.min(dist*.019,closeToWater?.44:Infinity));
 camera.far=Math.max(7100,dist+2150);
 camera.updateProjectionMatrix();
 sky.position.copy(camera.position);
 shadowAt();
 if(!wavesOnly&&!tiled)visibleDetails();
 if(!wavesOnly&&!tiled)reflectWater(renderer,scene,camera,dist,sky,floor);
 renderer.setRenderTarget(rt);
 // 相机静止时，保留已绘制的不透明场景与深度，仅替换原来水面可见的像素。
 // 会丢弃多重采样颜色的浏览器继续执行整场绘制。
 const partial=wavesOnly&&!/OculusBrowser/.test(navigator.userAgent);
 if(partial){camera.layers.set(1);renderer.autoClear=false;}
 renderer.render(scene,camera);
 if(partial){camera.layers.set(0);renderer.autoClear=true;}

 if(night.value>.001){renderer.setRenderTarget(glowRT);renderer.render(glowScene,postCamera)}
 renderer.setRenderTarget(null);renderer.render(postScene,postCamera);
 if(!tiled)updatePins();dirty=false;
}
function resize(){
 camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();controls.maxDistance=Math.max(1920,Math.min(4400,1940/camera.aspect));
 const ratio=Math.min(Math.max(1,devicePixelRatio),online?1.5:2,(online?1950:2880)/innerWidth,(online?1280:2000)/innerHeight);
 renderer.setPixelRatio(ratio);
 renderer.setSize(innerWidth,innerHeight,false);
 renderer.getDrawingBufferSize(post.uniforms.dims.value);
 rt.setSize(...post.uniforms.dims.value.toArray());glowRT.setSize(Math.ceil(rt.width/3),Math.ceil(rt.height/3));dirty=true;
}
let fixedView=false;
window.addEventListener('resize',()=>{
  resize();
  if(fixedView&&!tour){go(current,true);controls.maxPolarAngle=Math.PI*.64;controls.update()}
});
resize();
const nPresets=VIEWS.length;
for(let s of [-1,1]){
 const code=s<0?'W':'E';
 for(let k=1;k<=4;k++)VIEWS.push([code+k+' 科研楼','教学',385+223*s,[0,458,368,260,171][k],15,132,30,(k>2?142:38)*s,(s<0?'西翼':'东翼')+k+'号楼 教学楼 '+(s<0&&k===1?'红鸟学创空间':'')]);
}
for(const [key,x,y] of [['1A',776,602],['1B',907,549],['2A',782,766],['2B',925,732],['3',1123,549],['4A',1104,738],['4B',1207,790],['5A',1218,651],['5B',1316,546],['5C',1430,623],['6A',1326,728],['6B',1420,792],['6C',1531,728]])VIEWS.push(['南区 '+key,'生活',x,y,17,124,38,y<620?151:-26,'宿舍 公寓 住宅 南'+key]);
const pins=[];
for(let i of [2,6,39,18,13,12,15,16,7,5,8]){
 const [name,,x,y,z]=VIEWS[i];let b=document.createElement('button');
 b.innerText=name;b.onclick=()=>visit(i);$('labels').appendChild(b);
 pins.push([b,v3(x,y,i===39?4.7:i===2?9.8:i===6?28:i<nPresets?Math.max(14,z+12):i<nPresets+8?31:42),i]);
}
function updatePins(){
 if(!visiblePins)return;
 const boxes=[],w=innerWidth,h=innerHeight,dist=camera.position.distanceTo(controls.target);
 for(const [b,p,i] of pins){
   const q=p.clone().project(camera);
   const x=Math.round((q.x*.5+.5)*w),y=Math.round((-q.y*.5+.5)*h)-20;
   const ok=q.z<1&&q.z>=-1&&x>51&&x<w-51&&y>94&&y<h-92&&(i!==39||dist<170)&&!(i===15&&dist<235)&&!boxes.some(([u,v])=>Math.abs(x-u)<107&&Math.abs(y-v)<50);
   b.hidden=!ok;if(!ok)continue;
   boxes.push([x,y]);b.style.left=x+'px';b.style.top=y+'px';
 }
}
function flyTo(pos,d,e,a,instant=false,endFov=camera.fov){
 let t=controls.target.clone(),r=camera.position.clone().sub(t),az=Math.atan2(r.x,r.z),el=Math.asin(r.y/r.length());
 let target=a*Math.PI/180;
 let da=Math.atan2(Math.sin(target-az),Math.cos(target-az));
 fly={start:performance.now(),time:instant||matchMedia('(prefers-reduced-motion: reduce)').matches?1:Math.min(1960,830+pos.distanceTo(t)*2.1+Math.abs(da)*200),
   t,pos,az,el,da,fov:camera.fov,endFov,de:e*Math.PI/180-el,rad:r.length(),d,lift:Math.min(pos.distanceTo(t)*.36,130)};
 controls.autoRotate=false;
 if(instant)move(fly.start+1);
}
function move(now){
 const f=fly,u=Math.min(1,Math.max(0,(now-f.start)/f.time)),v=u*u*(3-2*u);
 controls.target.lerpVectors(f.t,f.pos,v);
 camera.fov=f.fov+(f.endFov-f.fov)*v;
 const a=f.az+v*f.da,e=f.el+v*f.de,d=f.rad+(f.d-f.rad)*v;
 camera.position.set(Math.sin(a)*Math.cos(e)*d,Math.sin(e)*d+Math.sin(Math.PI*v)*f.lift,Math.cos(a)*Math.cos(e)*d).add(controls.target);
 dirty=true;
 if(u===1){fly=null;controls.autoRotate=false;nextView=now+5200;}
}
function go(i,instant=false){
 // 清空残余惯性，两个独立外景之间直接剪接，不插值横穿楼体。
 controls.enableDamping=false;controls.update();controls.enableDamping=true;
 if(!instant&&!reducedMotion.matches)$('scene').animate([{opacity:.26},{opacity:1}],{duration:330,easing:'ease-out'});
 camera.zoom=1;fixedView=true;current=i;
 const [name,,x,y,z,d,e,a]=VIEWS[i];
 $('name').innerHTML=name+icon('down');$('name').setAttribute('aria-label',name+'，切换机位');
 // 贴近建筑时以变焦适应竖屏。向后移相机会穿过水岸连廊、树池或场地围栏。
 const ratio=camera.aspect;
 const portrait=ratio<1;
 const anchor=[3,18,19,22,23,24,25,29,30,31,32,33,34,35,36,37,38,39].includes(i);
 let scale=i===1?Math.min(2.96,Math.max(1,1.31/ratio)):portrait?Math.min(2.22,1.31/ratio):1;
 let fov=i===29?51:i===30?47:i===39?45:38;
 if(anchor&&portrait){
   scale=1;
   const fit=(i===29?1.035:i===30?.935:1.19)/ratio;
   fov=Math.min(91,Math.atan(Math.tan(fov*Math.PI/360)*fit)*360/Math.PI);
   if([19,25,31].includes(i))scale=Math.max(1,fit*Math.tan(38*Math.PI/360)/Math.tan(fov*Math.PI/360));
 }
 if(i===28&&portrait)scale=Math.min(1.99,Math.max(1,.828/ratio));
 flyTo(v3(x,y,z),d*scale,e<0?Math.asin(Math.sin(e*Math.PI/180)/scale)*180/Math.PI:e,a,true,fov);
}
const showcased=[29,0,1,18,19,28,3,25,39,30,35,36,26,27,38,37,6,23,33,34,5,22,31,13,32,15,16];
const itinerary=[29,0,18,19,28,3,25,39,30,26,38,36,37,31,1];
function touring(val){
 tour=val;
 $('tour').innerHTML=icon(tour?'pause':'play')+(tour?'暂停':'巡游');
 $('tour').setAttribute('aria-pressed',tour);
 controls.autoRotate=false;
 if(!tour&&camera.zoom!==1){camera.zoom=1;dirty=true}
 nextView=performance.now()+4800;
}
function visit(i){
 touring(false);panel(false);go(i);
}
function panel(show){
 $('panel').hidden=!show;$('searchbar').hidden=show;$('helpPanel').hidden=true;
 if(show){$('query').value='';filter='全部';list();$('query').focus()}
}
let filter='全部';
function list(){
 const q=$('query').value.trim().toLowerCase().replace(/\s/g,'');
 $('filters').innerHTML='';$('list').innerHTML='';
 for(const name of ['全部','近景','总览','主轴','教学','生活','运动']){
   const b=document.createElement('button');b.textContent=name;b.setAttribute('aria-pressed',name===filter);b.onclick=()=>{filter=name;list()};$('filters').appendChild(b);
 }
 const closeupViews=[29,39,30,31,37,36,26,27,38,28,18,19,3,25];
 const order=filter==='近景'?closeupViews:q?VIEWS.map((_,i)=>i):showcased;
 order.forEach(i=>{
   const [name,cat,x,y,z,d,e,a,tags]=VIEWS[i];
   const closeup=closeupViews.includes(i);
   if(filter!=='近景'&&filter!=='全部'&&filter!==cat)return;
   if(q&&!(name+cat+tags+(closeup?'近景':'')).toLowerCase().replace(/\s/g,'').includes(q))return;
   const b=document.createElement('button');b.innerHTML=icon('pin')+name+'<span class="type">'+cat+'</span>'+icon('right');
   if(i===current)b.className='selected';b.onclick=()=>visit(i);$('list').appendChild(b);
 });
 if(!$('list').childElementCount)$('list').innerHTML='<div class="empty">没有匹配项，试试楼号或其他名称。</div>';
 $('list').scrollTop=0;
}
function interrupt(){fixedView=false;fly=null;if(tour)touring(false);dirty=true}
function changeZoom(ratio){
 interrupt();let v=camera.position.clone().sub(controls.target);let dist=T.MathUtils.clamp(v.length()*ratio,controls.minDistance,controls.maxDistance);
 flyTo(controls.target.clone(),dist,Math.asin(v.y/v.length())*180/Math.PI,Math.atan2(v.x,v.z)*180/Math.PI);fly.time=285;
}
function step(n){visit(showcased[(Math.max(0,showcased.indexOf(current))+n+showcased.length)%showcased.length])}
$('name').onclick=$('browse').onclick=()=>panel($('panel').hidden);
$('query').oninput=()=>{filter='全部';list()};
$('query').onkeydown=e=>{if(e.key==='Enter')$('list').querySelector('button')?.click()};
$('close').onclick=()=>panel(false);
$('pins').onclick=()=>{visiblePins=!visiblePins;$('pins').setAttribute('aria-pressed',visiblePins);$('labels').hidden=!visiblePins;dirty=true};
$('labels').hidden=true;
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
$('home').onclick=()=>visit(0);$('campus').onclick=()=>visit(1);
$('plus').onclick=()=>changeZoom(.7);$('minus').onclick=()=>changeZoom(1.4);
$('tour').onclick=()=>{panel(false);touring(!tour)};
$('top').onclick=()=>{interrupt();flyTo(controls.target.clone(),camera.position.distanceTo(controls.target),89.98,0)};
$('help').onclick=()=>{let hidden=$('helpPanel').hidden;panel(false);$('helpPanel').hidden=!hidden};
$('dismiss').onclick=()=>$('helpPanel').hidden=true;
$('restore').onclick=$('clean').onclick=()=>{panel(false);document.body.classList.toggle('clean')};
// 分区重绘与重叠裁边使截图不依赖屏幕像素数。四个区域共用整幅画面的反射与景深。
function photograph(){
 const a=camera.aspect,W=a>=1?3840:Math.round(3840*a),H=a>=1?Math.round(3840/a):3840;
 const dest=document.createElement('canvas');dest.width=W;dest.height=H;
 const ctx=dest.getContext('2d'),margin=84;
 draw();
 const tw=Math.ceil(W/2),th=Math.ceil(H/2);
 try{
   renderer.setPixelRatio(1);
   const w=tw+margin*2,h=th+margin*2;
   renderer.setSize(w,h,false);
   post.uniforms.dims.value.set(w,h);
   rt.setSize(w,h);glowRT.setSize(Math.ceil(w/3),Math.ceil(h/3));
   for(let y=0;y<H;y+=th)for(let x=0;x<W;x+=tw){
     camera.setViewOffset(W,H,x-margin,y-margin,w,h);
     post.uniforms.crop.value.set((x-margin)/W,(H-y-th-margin)/H,w/W,h/H);
     draw(false,true);
     ctx.drawImage(renderer.domElement,margin,margin,tw,th,x,y,tw,th);
   }
 }finally{
   camera.clearViewOffset();post.uniforms.crop.value.set(0,0,1,1);resize();draw();
 }
 return dest;
}
$('photo').onclick=()=>{
 if(changing)setEvening(evening,true);
 const photo=photograph();photo.toBlob(blob=>{
 if(!blob)return;let a=document.createElement('a');a.download='港科广 · '+VIEWS[current][0]+' · '+(evening?'夜晚':'白天')+'.png';
 a.href=URL.createObjectURL(blob);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000)
 });
};

$('scene').addEventListener('pointerdown',()=>panel(false));
$('scene').addEventListener('dblclick',e=>{
 const ray=new T.Raycaster();ray.setFromCamera(new T.Vector2(2*e.clientX/innerWidth-1,1-2*e.clientY/innerHeight),camera);
 const hit=ray.intersectObjects(pickable,false)[0];if(!hit)return;
 interrupt();let v=camera.position.clone().sub(controls.target);
 flyTo(hit.point,Math.max(8,hit.distance*.48),Math.max(29,Math.asin(v.y/v.length())*180/Math.PI),Math.atan2(v.x,v.z)*180/Math.PI);
});
controls.addEventListener('start',interrupt);
controls.addEventListener('change',()=>{dirty=true});
window.addEventListener('keydown',ev=>{
 if(ev.key==='Escape'){panel(false);document.body.classList.remove('clean');interrupt();return}
 if(ev.target.tagName==='INPUT'||ev.ctrlKey||ev.metaKey||ev.altKey)return;
 if(ev.key==='ArrowLeft')step(-1);
 if(ev.key==='ArrowRight')step(1);
 if(ev.key===' '){ev.preventDefault();$('tour').click()}
 if(ev.key.toLowerCase()==='n'&&!ev.repeat)setEvening(!evening);
 if(ev.key.toLowerCase()==='h')$('clean').click();
 if(ev.key==='/'){ev.preventDefault();panel(true)}
});
const reducedMotion=matchMedia('(prefers-reduced-motion: reduce)');
let lastWave=0;
function loop(time){
 if(changing){
   let x=T.MathUtils.smoothstep(time-changing.start,0,780);
   night.value=changing.from+(changing.to-changing.from)*x;
   updateLighting();
   if(x>=1)changing=null;
 }
 if(tour&&!fly&&time>nextView)go(itinerary[(itinerary.indexOf(current)+1)%itinerary.length]);
 if(tour&&!fly&&!reducedMotion.matches&&time-lastWave>=1000/(compact?15:24)){
   camera.zoom=1+.044*T.MathUtils.smoothstep(time,nextView-4800,nextView);dirty=true;
 }
 if(fly)move(time);
 const lowWater=(current===26||current===27)&&controls.target.distanceTo(v3(380,455,-.25))<6;
 const floorHeight=lowWater?-.16:.54;
 controls.maxPolarAngle=Math.acos(T.MathUtils.clamp((floorHeight+.03-controls.target.y)/Math.max(1,camera.position.distanceTo(controls.target)),-.39,.16));
 controls.update(Math.min((time-last)*.001,.1));last=time;
 if(camera.position.y<floorHeight){camera.position.y=floorHeight;camera.lookAt(controls.target);dirty=true;}
 if(!fly)controls.target.y=T.MathUtils.clamp(controls.target.y,lowWater?-.59:0,70);
 // 只在靠近可见水面的视角持续更新。相机停下后复用反射图，切后台暂停。
 const target=controls.target;
 const nearWater=current!==28 && target.x>-275 && target.x< -166 && target.z> -87 && target.z<258 &&
   camera.position.distanceTo(target)<216 && (target.z<202 || (Math.abs(target.z-240)<19 && camera.position.distanceTo(target)>10));
 const animation=nearWater&&!document.hidden&&!reducedMotion.matches;
 const ripple=animation&&time-lastWave>=1000/(compact?15:24);
 if(dirty||ripple){
   if(animation)waterTime.value=time*.001;
   lastWave=time;
   draw(!dirty);
 }
 requestAnimationFrame(loop);
}
camera.position.set(0,300,400);
function showLinkedView(){
 const params=new URLSearchParams(location.hash.slice(1));
 const idx=VIEWS.findIndex(([name])=>name===params.get('view'));

 touring(false);panel(false);go(idx>=0?idx:29,true);controls.maxPolarAngle=Math.PI*.64;controls.update();
 setEvening(params.has('night')?params.get('night')==='1':true,true);draw();
}
// 开始交互显示
const preparing=online&&renderer.extensions.has('KHR_parallel_shader_compile')?renderer.compileAsync(scene,camera):null;
Promise.all([ready,preparing]).then(()=>{
window.addEventListener('hashchange',showLinkedView);
showLinkedView();
requestAnimationFrame(()=>{$('cover').classList.add('loaded');$('cover').inert=true;
 window.dispatchEvent(new Event('campus-ready'));requestAnimationFrame(loop)});
}).catch(e=>{console.error(e);if(online)return window.galleryFallback();$('cover').innerText='材质载入失败，请重新打开完整的校园文件。'});

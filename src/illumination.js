import {humanMaterial} from './human_material.js';
/* 场景空间灯光。把各灯半径覆盖的区域分成 8 米方格，每个片元最多取相邻 12 盏。 */
import * as T from 'three';
import {makeSwanMaterials} from './plumage.js';
import {images,atmosphere,reflectionCode,surfaces,roadKeys,walkKeys,woodKeys,lawnKeys} from './realism.js';
export const night={value:0},waterTime={value:0};
const wakes={value:new Float32Array(DATA.wakes.flat())};
const reflected={value:null}, mirrorVP={value:new T.Matrix4()},reflectAmount={value:0};
function lightGrid(){
 const n=144, k=12, cells=Array.from({length:n*n},()=>[]);
 for(const [x,y,h,r,hex,p] of DATA.lamps||[]){
   const rgb=new T.Color(hex).multiplyScalar(p);
   const a=[x,h,-y,r,rgb.r,rgb.g,rgb.b,1];
   for(let i=Math.max(0,Math.floor((x-r)/8)+72);i<=Math.min(n-1,(x+r)/8+72);i++)
   for(let j=Math.max(0,Math.floor((-y-r)/8)+72);j<=Math.min(n-1,(-y+r)/8+72);j++){
     let d=Math.hypot(x-(i-71.5)*8,-y-(j-71.5)*8);
     if(d<r+5.7)cells[i+n*j].push({a,score:p/(.15+(d/r)**2)});
   }
 }
 const data=new Float32Array(n*n*k*8);
 cells.forEach((cell,id)=>cell.sort((a,b)=>b.score-a.score).slice(0,k).forEach(({a},i)=>data.set(a,8*(id*k+i))));
 const tex=new T.DataTexture(data,n*k*2,n,T.RGBAFormat,T.FloatType);tex.needsUpdate=true;return tex;
}
const grid={value:lightGrid()};
const utils=`
uniform float night;
float hash2(vec2 p){
 vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);
}
float noise(vec2 p){
 vec2 i=floor(p),u=fract(p);u=u*u*(3.-2.*u);
 return mix(mix(hash2(i),hash2(i+vec2(1,0)),u.x),mix(hash2(i+vec2(0,1)),hash2(i+vec2(1)),u.x),u.y);
}
${atmosphere}`;
export const skyMaterial=new T.ShaderMaterial({uniforms:{night,...images},side:T.BackSide,depthWrite:false,
 vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
 fragmentShader:utils+'varying vec3 v;void main(){gl_FragColor=vec4(skyColor(normalize(v)),1.);}'});
// 沙盘底板在远处渐入天空，避免河道远端出现一条突兀的深色水平线。
export function softenHorizon(floor) {
 floor.material.onBeforeCompile=s=>{
    Object.assign(s.uniforms,{night,...images});
    s.fragmentShader=utils+"\n"+s.fragmentShader.replace('#include <opaque_fragment>',`
      vec3 ray=normalize((vec4(-vViewPosition,0.)*viewMatrix).xyz);
      float horizon=(1.-smoothstep(.0,.075,-ray.y))*smoothstep(730.,2010.,length(vViewPosition));
      outgoingLight=mix(outgoingLight,skyColor(ray),horizon);
      #include <opaque_fragment>`);
 };
 floor.material.fog=false;
}
const lightShader=utils+`
varying vec3 wp;
uniform sampler2D lampTable;
vec3 spill(vec3 pos,vec3 N){
 if(night<.001||pos.y>46.)return vec3(0.);
 ivec2 tile=ivec2(floor(pos.xz*.125))+ivec2(72);
 if(min(tile.x,tile.y)<0||max(tile.x,tile.y)>=144)return vec3(0.);
 vec3 sum=vec3(0.);
 for(int t=0;t<12;t++){
  ivec2 loc=ivec2(tile.x*24+t*2,tile.y);
  vec4 lamp=texelFetch(lampTable,loc,0);
  if(lamp.w<=.001)break;
  vec3 diff=lamp.xyz-pos;
  float d2=dot(diff,diff), q=d2/(lamp.w*lamp.w);
  if(q>=1.)continue;
  float visibility=.12+.88*max(0.,dot(N,diff*inversesqrt(.01+d2)));
  float attenuation=(1.-q)*(1.-q)/(.15+4.9*q);
  sum+=texelFetch(lampTable,loc+ivec2(1,0),0).rgb*(visibility*attenuation);
 }
 return sum*night*mix(1.,.37,smoothstep(.5,.9,-N.y));
}`;
const windows=`
 vec3 incoming=normalize(wp-cameraPosition);
 vec3 reflection=reflect(incoming,N);
 vec3 env=skyColor(normalize(vec3(reflection.x,max(.002,reflection.y),reflection.z)));
 float angle=1.-max(0.,dot(-incoming,N));
 float loc=abs(N.x)>.7?wp.z:wp.x;
 float h=FLOOR_HEIGHT, f=FIRST_HEIGHT;
 float level=wp.y<f ? wp.y/f : 1.+(wp.y-f)/h;
 vec2 room=vec2(loc/ROOM_WIDTH,level);
 float id=hash2(floor(room)+floor((abs(N.x)>.7?wp.x:wp.z)*.16));
 float blinds=smoothstep(.12,.24,id);
 float horiz=step(.88,abs(N.y));
 float bright=1.-smoothstep(THRESHOLD-.065,THRESHOLD+.065,id);
 vec2 footprint=min(fwidth(room),vec2(.52));
 float ribbon=(1.-smoothstep(.014,.046+footprint.y*.59,abs(fract(room.y)-.815)))*.055/(.055+footprint.y);
 float stripes=.967+.033*sin(wp.y*58.)*(1.-smoothstep(.023,.079,footprint.y*h));
 stripes*=.68+.32*smoothstep(.16,.77,fract(room.y));
 stripes*=.8+.2*smoothstep(.018,.055,min(fract(room.x),1.-fract(room.x)));
 float warm=hash2(floor(room*vec2(.45,1.))+9.8);
 vec3 interior=mix(vec3(1.,.59,.258),vec3(.66,.823,1.),smoothstep(.38,.84,warm));
 vec3 tint=mix(vec3(.43,.63,.77),vec3(.72,.86,.96),id);
 vec3 glassEnv=surroundings(wp,reflection);
 float vertical=.65+.35*smoothstep(.08,.42,fract(room.y));
 vec3 daylight=(.183*outgoingLight+glassEnv*(.49+.34*pow(angle,3.)+.15*id)*tint)*stripes;
 daylight+=.023*vec3(.30,.53,.71)*(1.-horiz);
 daylight+=interior*(1.-horiz)*bright*(.017+.05*ribbon);
 vec3 nightPane=mix(vec3(.002,.006,.014)+env*.058,interior*(.107+id*.58+.37*ribbon)*stripes*vertical,bright*(1.-horiz));
 float mullion=(1.-smoothstep(.008,.025+footprint.x,abs(fract(room.x*3.)-.5)))*.03/(.03+footprint.x);
 float paneFade=1.-smoothstep(80.,228.,length(cameraPosition-wp));
 nightPane*=1.-.25*mullion*paneFade;
 nightPane+=interior*vec3(.013,.011,.008)*blinds+.16*outgoingLight;
 nightPane+=glassEnv*vec3(.4,.55,.713)*(.51+angle*angle*.55);
 outgoingLight=mix(daylight,nightPane,night)+.13*albedo*pool;
`;
// 首层只保留外立面玻璃、环境反射与背光。
const foyer=`
 vec3 eyeRay=normalize(wp-cameraPosition);
 vec3 refl=reflect(eyeRay,N);
 float cosine=clamp(dot(-eyeRay,N),.02,1.);
 vec3 reflection=surroundings(wp,refl);
 float facing=pow(1.-cosine,3.);
 float edge=smoothstep(.03,1.4,wp.y);
 float warmth=.60+.40*noise(vec2(wp.x+wp.z,wp.y)*.54);
 vec3 glassDay=.19*outgoingLight+(.55+.35*facing)*reflection*vec3(.53,.77,.84);
 vec3 glassNight=vec3(.285,.162,.069)*warmth*(.52+.48*edge)+(.54+.24*facing)*reflection+.075*outgoingLight;
 outgoingLight=mix(glassDay,glassNight,night)+pool*albedo*.106;
`;
const waterDecl=`
uniform sampler2D lake;uniform mat4 mirrorVP;uniform float reflectAmount;
uniform float waterTime;
uniform vec4 wakes[5];
// 在世界坐标里求连续坡度，短波达到像素尺度时淡出。
vec2 slope(vec2 p) {
 vec2 i=floor(p),f=fract(p),u=f*f*(3.-2.*f);
 float a=hash2(i), b=hash2(i+vec2(1,0)), c=hash2(i+vec2(0,1)),d=hash2(i+1.);
 return 6.*f*(1.-f)*(vec2(b-a,c-a)+(a-b-c+d)*u.yx);
}
vec3 glints(vec3 N,vec3 V,float rough){
 if(night<.001)return vec3(0);
 ivec2 tile=ivec2(floor(wp.xz*.125))+ivec2(72);
 if(min(tile.x,tile.y)<0||max(tile.x,tile.y)>=144)return vec3(0.);
 vec3 sparkle=vec3(0);
 for(int t=0;t<12;t++){
    ivec2 uv=ivec2(tile.x*24+t*2,tile.y);
    vec4 l=texelFetch(lampTable,uv,0);
    if(l.w<.001)break;
    vec3 d=l.xyz-wp;
    float r=dot(d,d)/(l.w*l.w);
    if(r>1.||d.y<=0.)continue;
    vec3 h=normalize(normalize(d)+V);
    float spec=pow(max(0.,dot(h,N)),mix(105.,37.,rough));
    sparkle+=texelFetch(lampTable,uv+ivec2(1,0),0).rgb*(spec*(1.-r)*(1.-r)*2.1/(.34+r));
 }
 return sparkle*night;
}
`;
const water=`
 vec2 pos=wp.xz;
 vec3 V=normalize(cameraPosition-wp);
 float dist=length(cameraPosition-wp);
 float px=min(.75,length(fwidth(pos)));
 float t=waterTime;
 float calm=wp.y>0.? .53:1.;
 float wind=.57+.64*noise(.35*pos+vec2(.072,-.113)*t);
 mat2 turn=mat2(.868,.496,-.496,.868);
 vec2 p=turn*pos;
 vec2 wave=vec2(.006,.009)*slope(pos*vec2(.68,1.5)+vec2(.109,-.28)*t);
 wave+=vec2(.007,.013)*slope(p*vec2(1.24,3.97)-vec2(.12,.47)*t)*(1.-smoothstep(.042,.42,px));
 wave+=vec2(.006,.009)*slope((pos.yx+wave.yx*.32)*vec2(9.9,2.14)+vec2(.6,.12)*t)*(1.-smoothstep(.016,.19,px));
 wave+=.006*slope(p*vec2(12.,22.)+vec2(.58,-.81)*t)*(1.-smoothstep(.005,.082,px));
 wave+=.0053*slope((p+wave.yx*.39)*vec2(23.,44.)+vec2(.93,-1.13)*t)*(1.-smoothstep(.004,.055,px));
 vec2 windUV=mat2(.382,-.924,.924,.382)*p;
 wave+=vec2(.005,.013)*slope(windUV*vec2(3.,16.)+vec2(.083,-.74)*t)*(1.-smoothstep(.025,.42,px));
 float fetch=.58+.63*noise(p*.095);
 wave*=wind*calm*fetch;
 float shade=0.;
 for(int i=0;i<5;i++){
   vec4 b=wakes[i];vec2 delta=(pos-b.xy)/b.w;
   if(dot(delta,delta)>6.5)continue;
   vec2 fwd=vec2(cos(b.z),sin(b.z)),lat=vec2(-fwd.y,fwd.x);
   vec2 q=vec2(dot(delta,fwd)+.091,dot(delta,lat));
   float r=length(q*vec2(.665,1.))+.001;
   float mask=(1.-smoothstep(.27,1.39,r))*(.79-.19*q.x/r);
   float phase=46.*r-4.32*t+.56*noise(5.*pos);
   wave+=.036*mask*(.73*sin(phase)+.27*sin(phase*1.56))*(.442*q.x*fwd+q.y*lat)/r;
   shade=max(shade,1.-smoothstep(.205,.36,r));
 }
 vec3 wr=normalize(vec3(wave.x,1.,wave.y));
 vec3 R=reflect(-V,wr);
 vec4 m=mirrorVP*vec4(wp,1.);
 vec2 uv=m.xy/max(.001,m.w)*.5+.5;
 vec2 camWave=(viewMatrix*vec4(wave.x,0.,wave.y,0.)).xy;
 float graz=1.-clamp(dot(V,wr),0.,1.);
 float amount=(1.-smoothstep(44.,310.,dist))*(1.-.82*shade);
 // 波纹沿观察方向将倒影分成短片；离岸灯的亮点保留细长的光路。
 vec2 skew=vec2(camWave.x*.44,dot(wave,normalize(V.xz+vec2(1.e-6)))*1.08);
 float lod=clamp(.185+1.42*smoothstep(26.,225.,dist)+.49*wind,0.,2.35);
 vec2 loc=clamp(uv+skew*amount,.001,.999);
 vec2 dy=vec2(0.,(.00054+.0019*wind)*amount);
 vec3 img=textureLod(lake,loc,lod).rgb*.66;
 img+=.17*(textureLod(lake,loc-dy,lod).rgb+textureLod(lake,loc+dy,lod).rgb);
 vec3 ref=mix(skyColor(R)*vec3(.54,.74,.84),img,reflectAmount);
 float fres=.144+.79*pow(graz,3.32);
 float sparkle=pow(max(0.,dot(R,normalize(vec3(-.78,1.09,.61)))),485.);
 vec3 deep=mix(vec3(.01,.043,.04),vec3(.001,.004,.009),night);
 deep*=.81+.33*noise(pos*.24);
 vec3 base=deep+.053*outgoingLight+.035*pool;
 // 以亚像素短波足迹调制投影，远处不会变成等距的折线。
 float capillary=noise(vec2(p.x*9.4,p.y*29.6-t*1.31));
 float mask=(1.-smoothstep(.13,.59,px))*wind*calm;
 ref*=1.+(capillary-.5)*mask*mix(.28,.67,night);
 vec3 lakeLight=mix(base,ref,clamp(fres+.082*night,.095,.96));
 lakeLight+=glints(wr,V,.29*wind)+sparkle*mix(vec3(2.8,2.44,1.84),vec3(.09,.145,.23),night);
 outgoingLight=lakeLight*(1.-shade*.68);
`;
const mirrorPlane={value:-1000};
function material(type,fx='',decl='',color='',norm=''){
 const mat=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,flatShading:true,roughness:.72});
 mat.onBeforeCompile=s=>{
   Object.assign(s.uniforms,{...images,mirrorPlane,night,waterTime,wakes,lampTable:grid,lake:reflected,mirrorVP,reflectAmount});
   s.vertexShader='varying vec3 wp;\n'+s.vertexShader.replace('#include <project_vertex>',`
    vec4 wpos=vec4(transformed,1.);
    #ifdef USE_INSTANCING
      wpos=instanceMatrix*wpos;
    #endif
    wp=(modelMatrix*wpos).xyz;
    #include <project_vertex>`);
   s.fragmentShader='uniform float mirrorPlane;\n'+lightShader+(/surroundings|vicinity/.test(fx)?reflectionCode:'')+decl+'\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+color)
    .replace('#include <clipping_planes_fragment>','if(wp.y<mirrorPlane)discard;')
    .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+norm)
    .replace('#include <opaque_fragment>',`
      vec3 N=normalize(vec3(vec4(normal,0.)*viewMatrix));
      vec3 pool=spill(wp,N);
      vec3 albedo=diffuseColor.rgb;
      outgoingLight+=pool*(.73*albedo+.025);
      ${fx}
      #include <opaque_fragment>`);
 };mat.customProgramCacheKey=()=>type;
 return mat;
}
const {grass,road,walk,bark,wood,stone:concrete}=surfaces(material);
export {grass};
export const solid=material('外墙',`
   float reach=1.-smoothstep(21.,148.,length(wp-cameraPosition));
   if(reach>.0 && albedo.g>.12){
     vec2 panel=vec2(abs(N.x)>.68?wp.z:wp.x,abs(N.y)>.68?wp.z:wp.y);
     vec3 grain=texture2D(wall,panel/3.8).rgb;
     outgoingLight*=1.+reach*clamp(.48*(grain.g-.535)+.083*(noise(panel*.42)-.5),-.19,.16);
   }`,'uniform sampler2D wall;');
const leaf=material('枝叶',`float back=pow(max(0.,dot(normalize(wp-cameraPosition),normalize(vec3(-.78,1.09,.61)))),3.);
 outgoingLight+=albedo*(vec3(.069,.088,.046)+vec3(.4,.47,.11)*back)*(1.-night);`,'',`
 float dapple=noise(wp.xz*vec2(3.6,4.2)+wp.y)*.66+noise(wp.xy*7.5)*.34;
 diffuseColor.rgb*=.54+.81*dapple;
 if(diffuseColor.r>diffuseColor.g)diffuseColor.rgb*=.72+.49*noise(45.*wp.xy+wp.z);`);
leaf.flatShading=false;leaf.roughness=.72;
const walkers=humanMaterial(material);
const windowsFor=(tag,level,width,rate,first=level)=>material(tag,windows.replaceAll('FIRST_HEIGHT',first.toFixed(3)).replaceAll('ROOM_WIDTH',width.toFixed(3)).replaceAll('FLOOR_HEIGHT',level.toFixed(3)).replaceAll('THRESHOLD',rate.toFixed(3)));
const office=windowsFor('办公',3.73,3.7,.54,5.73),lab=windowsFor('科研',4.55,4.55,.43,5.4),flat=windowsFor('宿舍',3.1,3.38,.32,4.24);
const library=windowsFor('图书馆',4.7,3.7,.4,5.4),north=windowsFor('北区',3.15,3.5,.34);
export const river=material('水体',water,waterDecl);
const rim=material('金色檐下灯','outgoingLight=albedo*vec3(1.,.708,.446)*(.88+night*3.54);');
const downlight=material('天井灯','outgoingLight=albedo*(.84+night*2.41);');
const strong=material('灯芯','outgoingLight=albedo*(1.0+night*6.1);');
const led=material('灯带','outgoingLight=albedo*(.741+night*2.94);');
const stepLamp=material('木阶暖光','outgoingLight=albedo*vec3(1.,.855,.77)*(.515+night*1.987);');
const weak=material('间接光','outgoingLight+=albedo*night*.66;');
const bird=material('红鸟','outgoingLight+=albedo*vec3(.56,.44,.32)*night;');
bird.roughness=.31;bird.metalness=.14;
const swanMaterial=makeSwanMaterials(material);
const stone=material('石刻',`
 float facing=max(0.,dot(N,normalize(vec3(-.87,.31,.18))));
 outgoingLight=outgoingLight*(.77+.62*facing)+night*.12*albedo*(.33+facing);`,'',`
 diffuseColor.rgb*=.95+.096*noise(wp.xy*168.);`);
const plaque=material('浅灰色石材','outgoingLight+=night*albedo*.225;','','diffuseColor.rgb*=.948+.058*noise(wp.xy*82.)+.043*noise(wp.xy*vec2(82.,3.8));');
const backlit=material('字背灯','outgoingLight=albedo*(.62+night*.19);');
const letter=material('校徽与题字','outgoingLight+=albedo*night*.62;');
letter.roughness=.41;letter.metalness=.28;
const lobby=material('首层门厅',foyer);
const fins=material('拉丝铝板',`
  vec3 ray=normalize(wp-cameraPosition);
  vec3 R=reflect(ray,N);
  float edge=pow(1.-max(.0,dot(-ray,N)),2.65);
  vec2 uv=vec2(wp.x+.67*wp.z,wp.y);
  float streak=noise(uv*vec2(63.,.91))-.5;
  vec3 coat=mix(vec3(.63,.81,1.),vec3(.88,.79,.59),night);
  outgoingLight*=1.09+streak*.12;
  outgoingLight+=coat*vicinity(wp,R,3.1)*(.255+.31*edge+.15*streak)+(.084+.035*streak)*coat*(1.-night);
  outgoingLight+=(.14+.26*edge)*pool*albedo;
`);
fins.roughness=.32;fins.metalness=.26;
const gymLetters=material('体育馆南门题字','outgoingLight=mix(outgoingLight,vec3(1.75,1.44,1.025)+.08*outgoingLight,night);');
const metallic=material('金属',`
  vec3 eyeDir=normalize(wp-cameraPosition);
  vec3 R=reflect(eyeDir,N);
  float factor=.071+.216*pow(1.-max(0.,dot(-eyeDir,N)),3.);
  outgoingLight+=sqrt(albedo)*surroundings(wp,R)*factor;
`,'',`
  float brush=noise(vec2(wp.x+wp.z,wp.y)*vec2(91.,2.));
  diffuseColor.rgb*=1.+.075*(brush-.5)*(1.-smoothstep(5.,30.,length(cameraPosition-wp)));
`);metallic.roughness=.37;metallic.metalness=.20;
export function classify(key,ob){
 if(ob.name.startsWith('@行人'))return walkers;
 if(ob.family==='garden')return key.startsWith('叶')?leaf:bark;
 if(roadKeys.includes(key))return road;
 if(walkKeys.includes(key))return walk;
 if(woodKeys.includes(key))return wood;
 if(['#d2c5af','616866','4c5352','888a84','978f81','b1aea7','d8d3c8','c5c2ba','9f9f97','8b9490','b8b7a6','c4c7be','a6aca7','c3c3bc','babdbb','c0beba'].includes(key))return concrete;
 if(key==='g#344e55')return lobby;
 if(ob.name.includes('弧形阶座')&&key.startsWith('l#'))return stepLamp;
 if(key==='m#385069')return gymLetters;
 if(lawnKeys.includes(key))return grass;
 if(key==='g#4e899b'||key.startsWith('w#'))return river;
 if(key.startsWith('g#'))return ob.family==='north'?north:/住宅/.test(ob.name)?flat:/图书馆/.test(ob.name)?library:ob.family==='academic'?lab:office;
 if(ob.name.includes('活动中心')&&key.startsWith('m#'))return fins;
 if(ob.family==='academic'&&key.startsWith('L#'))return downlight;
 if(ob.name.includes('行政大楼')&&key.startsWith('l#'))return rim;
 if(ob.name.includes('黑天鹅'))return swanMaterial(key);
 if(ob.name.includes('科技史石刻'))return stone;
 if(ob.name.includes('校名墙')){
   if(key==='l#e6f6ff')return backlit;
   if(key==='m#183780'||key==='m#edb749')return letter;
   if(['e4e8eb','e0e5e8','dbe0e5','e9ecf0','c6cdd2'].includes(key))return plaque;
 }
 if(ob.name.includes('日晷')&&['m#b51024','m#e30d28','m#ff2339'].includes(key))return bird;
 return ({'L#':strong,'l#':led,'s#':weak,'m#':metallic})[key.slice(0,2)]||solid;
}
const bounce=new T.WebGLRenderTarget(800,500,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
const cam=new T.PerspectiveCamera(),axis=new T.Vector3(),look=new T.Vector3();
const plane=new T.Plane(new T.Vector3(0,1,0),.655);
export function reflectWater(renderer,scene,camera,dist,sky,floor){
 if(!renderer.extensions.has('EXT_color_buffer_float')){
   bounce.texture.type=T.UnsignedByteType;
 }
 reflected.value=bounce.texture;
 reflectAmount.value=1.-T.MathUtils.smoothstep(dist,335,600);
 if(reflectAmount.value<=0)return;
 const size=renderer.domElement;
 const scale=typeof RAW==='undefined'?1.03:innerWidth<780?.59:.79;
 bounce.setSize(Math.min(2304,Math.ceil(size.width*scale)),Math.min(1536,Math.ceil(size.height*scale)));
 cam.copy(camera);
 camera.getWorldDirection(axis);
 const pool=camera.position.z>196 && camera.position.z<286 && dist<68;
 plane.constant=pool?-.2:.654;cam.position.y=(pool?.42:-1.3)-camera.position.y;axis.y*=-1;
 cam.up.set(0,-1,0);cam.lookAt(look.copy(cam.position).add(axis));cam.updateMatrixWorld();
 mirrorVP.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
 mirrorPlane.value=-plane.constant;river.visible=false;floor.visible=false;
 sky.position.copy(cam.position);
 renderer.setRenderTarget(bounce);renderer.render(scene,cam);
 mirrorPlane.value=-1000;floor.visible=true;river.visible=true;
 sky.position.copy(camera.position);
}

import {contactCode,contactTable} from './contacts.js';
import * as T from 'three';
const loader=new T.TextureLoader(),cubeLoader=new T.CubeTextureLoader();
const tasks=[],maps={};
for(const [name,url] of Object.entries(TEXTURES)){
 if(name.startsWith('probe'))continue;
 tasks.push(loader.loadAsync(url).then(tex=>{
   tex.wrapS=T.RepeatWrapping;
   const sky=name==='day'||name==='dusk';
   tex.wrapT=sky?T.ClampToEdgeWrapping:T.RepeatWrapping;
   tex.anisotropy=sky?2:6;
   maps[name].value=tex;
 }));
 maps[name]={value:null};
}
const probes=['water','campus','court','north'];
const baked=!!TEXTURES.probewater00;
if(baked)for(const place of probes)for(let i=0;i<2;i++){
 const name='probe'+place+i;
 maps[name]={value:null};
 tasks.push(cubeLoader.loadAsync(Array.from({length:6},(_,k)=>TEXTURES[name+k])).then(t=>{maps[name].value=t}));
}
export const ready=Promise.all(tasks);
export const images={...maps,occluders:contactTable};
export const atmosphere=`
uniform sampler2D day,dusk;
vec3 skyColor(vec3 v){
 v=normalize(v);
 float t=max(.008,v.y),u=atan(v.z,v.x)/6.2831853,h=asin(min(1.,t))/3.141593+.5;
 // 为全景的经度断点指定连续的梯度，消除天空中单独一条模糊的竖缝。
 vec2 uv=vec2(u,h),dx=dFdx(uv),dy=dFdy(uv);
 dx.x-=round(dx.x);dy.x-=round(dy.x);
 vec3 cloud=textureGrad(day,uv+vec2(.204,0.),dx,dy).rgb;
 vec3 rose=textureGrad(dusk,uv+vec2(.26,0.),dx,dy).rgb;
 float sun=clamp(dot(v,normalize(vec3(-.78,1.09,.61))),.0,1.);
 vec3 blue=pow(cloud,vec3(2.44,1.91,1.62))*vec3(.97,1.01,1.09);
 blue+=vec3(.24,.17,.075)*pow(sun,31.)+3.*pow(sun,1600.);
 blue=mix(vec3(.74,.827,.913),blue,smoothstep(.004,.142,t));
 vec3 sunset=pow(rose,vec3(3.0,2.74,2.41))*vec3(.77,.64,.585);
 vec3 evening=mix(sunset,vec3(.003,.018,.09),smoothstep(.0,.43,t)*.93);
 evening*=mix(vec3(1.,1.,1.),vec3(.39,.67,1.15),smoothstep(.013,.29,t));
 evening+=vec3(.022,.039,.088)*smoothstep(.35,.92,cloud.r)*smoothstep(.0,.22,t);
 // 日落后的暖带只贴近地平线，中天保留靛蓝。
 float glow=pow(max(0.,1.-abs(t-.092)*6.2),2.)*(.29+.71*rose.r);
 evening+=vec3(.058,.008,.009)*glow;
 evening+=vec3(.021,.001,.024)*smoothstep(.018,.15,t)*(1.-smoothstep(.15,.43,t))*(.35+.65*rose.b);
 return mix(blue,evening,night);
}`;
// 玻璃用四个实景模型内的取样位置。高度增大后，逐渐回到清晰的远天。
const reflectiveScene=baked?`
 ${probes.map(p=>'uniform samplerCube probe'+p+'0,probe'+p+'1;').join('\n')}
 vec3 vicinity(vec3 pos,vec3 R,float blur){
   vec3 q=normalize(vec3(R.x,R.y+(pos.y-5.2)*.021,R.z));
   vec3 a,b;
   if(pos.x>-140.){a=textureCube(probecourt0,q,blur).rgb;b=textureCube(probecourt1,q,blur).rgb;}
   else if(pos.z>209.){a=textureCube(probecampus0,q,blur).rgb;b=textureCube(probecampus1,q,blur).rgb;}
   else if(pos.z<23.){a=textureCube(probenorth0,q,blur).rgb;b=textureCube(probenorth1,q,blur).rgb;}
   else{a=textureCube(probewater0,q,blur).rgb;b=textureCube(probewater1,q,blur).rgb;}
   vec3 site=pow(mix(a,b,night),vec3(2.2));
   return mix(site,skyColor(R),smoothstep(.33,.68,q.y));
 }`:`
 vec3 vicinity(vec3 pos,vec3 R,float blur){
  return mix(vec3(.04,.071,.083)*(1.-.86*night),skyColor(R),smoothstep(-.06,.22,R.y+.014*pos.y));
 }`;
export const reflectionCode=reflectiveScene+'vec3 surroundings(vec3 pos,vec3 R){return vicinity(pos,R,0.); }';
export const roadKeys=['878e92','b7b9b6','8eb9a9','86b8ab'];
export const walkKeys=['c7c9c8','d2d1cd','aeb3ac','a6a7a1','#dedbd3','#d5d2c9','#d6d7d5','#dcdad5','#d6d3ca','#d7d9d5','#e7e5dc','#efecdf','#e2dfd7','c8c7bf','d9d8d1','#d4d5cf','#d9d7cd','#dbdad1','#d4d5c9','#e9dfcc','#d4d2cb','eee9dc','d7bf9d','d4d0c3','e9dfc8','ece8df','f5e7d0','e1ded6','dbd9ce','e6ddc8','d4d1c9','d1d0cc','e5e3db','e1e0d8','bec0bb','d2cfc8','b2aea6','b4b5b2','eee9db','d5d0bb'];
export const woodKeys=['#a27450','#ac7755','#584842','#985c4d','#b48868','624536','533729','744833','896146','574030','9f6847','865a42','976a50','8e5e43','a67451','8e5c40','614734','b6815a','744e39','81593e','a97c58','bd8661','926047','956b49','ab8058'];
export const lawnKeys=['#92b260','#92a45c','#b3ca71','#689551','#778d48','96b26f','#73994a','#7d9e4e','#7f9f50','#729445','9abb68','a2bc73','778e46','96b365','8fab64','69986b','7fa766','86b06a'];
// 以世界坐标的米为单位取样，分块生成的相邻路段、岸墙和台阶仍可连续铺装。
export function surface(material,key,size,strength,tint,extra='',vertical=false){
 const norm=`
   vec3 faceN=normalize(vec3(vec4(normal,0.)*viewMatrix));
   vec3 right=abs(faceN.y)>.68?vec3(1,0,0):normalize(cross(vec3(0,1,0),faceN));
   vec3 top=abs(faceN.y)>.68?vec3(0,0,1):vec3(0,1,0);
   vec2 st=${vertical?'vec2(abs(faceN.y)>.68?wp.x:(abs(faceN.x)>.69?wp.z:wp.x),abs(faceN.y)>.68?wp.z:wp.y)':'wp.xz'}/${size.toFixed(3)};
   vec3 tone=texture2D(${key},st).rgb;
   float gray=dot(tone,vec3(.299,.587,.114));
   vec2 bump=texture2D(${key}_n,st).rg*2.-1.;
   float shade=noise(wp.xz*.175)*.52+noise(wp.xz*1.413)*.29+noise(wp.xz*.045)*.19;
   ${tint}
   normal=normalize(normal+(mat3(viewMatrix)*(right*bump.x+top*bump.y))*${strength.toFixed(3)});
 `;
 const contact=key==='bark'?'':'outgoingLight*=contact(wp);';
 return material('表面'+key,extra+contact,'uniform sampler2D '+key+','+key+'_n;'+contactCode,'',norm);
}
export function surfaces(material){
 const grass=surface(material,'grass',2.84,.87,`
   vec2 p2=mat2(.802,-.597,.597,.802)*st*.46;
   vec3 patches=texture2D(grass,p2).rgb;
   float mow=smoothstep(-.55,.55,sin(dot(wp.xz,vec2(1.69,.62))+.35*shade));
   float moisture=smoothstep(.22,.69,patches.g+.24*(shade-.5));
   bump=mix(bump,texture2D(grass_n,p2).rg*2.-1.,.28);
   diffuseColor.rgb*=mix(vec3(1.06,.94,.83),vec3(.88,1.02,1.),moisture)*(.964+.072*mow);
   float green=clamp(.55+2.4*(tone.g-tone.r)+.86*(shade-.5),0.,1.);
   diffuseColor.rgb*=mix(vec3(1.09,.83,.61),vec3(.31,.835,.41),green)*(.56+shade*.66);
   diffuseColor.rgb*=clamp(.21+.79*pow(gray*1.93,2.)+.58*(patches.g-.48),.19,1.65);
 `);
 grass.roughness=.945;
 const road=surface(material,'road',5.64,.58,`
   vec2 rotated=mat2(.766,.643,-.643,.766)*st*.78;
   float wear=smoothstep(.305,.695,noise(wp.xz*.155));
   float detail=texture2D(road,rotated).r;
   gray=mix(max(.182,gray),max(detail,.19),wear);
   bump=mix(bump,texture2D(road_n,rotated).rg*2.-1.,wear);
   float grayness=diffuseColor.g-diffuseColor.r;
   vec3 coat=grayness>.06?vec3(.65,.76,.76):vec3(.62,.644,.65);
   diffuseColor.rgb*=coat*clamp(.294+1.935*gray+.29*(shade-.5),.24,1.62);
 `,`outgoingLight+=pool*.013*pow(max(.0,N.y),6.);`);
 road.roughness=.645;
 const walk=surface(material,'walk',3.58,.74,`
   vec2 grid=st*vec2(4.,6.);
   grid.x+=mod(floor(grid.y),2.)*.5;
   float grainId=hash2(floor(grid)+.34);
   float fade=1.-smoothstep(20.,91.,length(cameraPosition-wp));
   float scale=.814+.48*(shade-.5)+fade*(.181*(grainId-.5));
   diffuseColor.rgb*=vec3(.84,.9,.958)*scale*clamp(.12+1.55*gray,.44,1.37);
 `,`float edge=pow(1.-clamp(dot(N,normalize(cameraPosition-wp)),0.,1.),4.);
 outgoingLight+=edge*(.013+.033*night)*pool;`);
 walk.roughness=.525;
 const bark=surface(material,'bark',1.77,.98,`
   diffuseColor.rgb*=vec3(1.09,1.09,1.085)*(.15+2.6*gray);
 `,'',true);
 bark.flatShading=false;bark.roughness=.94;
 const wood=surface(material,'wood',1.35,.51,`
   diffuseColor.rgb*=vec3(1.12,1.05,1.)*(.06+2.37*gray);
 `,'',true);
 wood.roughness=.49;
 const stone=surface(material,'stone',2.4,.76,`
   diffuseColor.rgb*=clamp(.12+2.25*gray,.52,1.47);
 `,'',true);
 return {grass,road,walk,bark,wood,stone};
}

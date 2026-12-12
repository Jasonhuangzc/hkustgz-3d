/* 黑天鹅。以水纹使用的同一组坐标还原鸟体朝向，羽枝沿颈与翼分别排布。 */
export function makeSwanMaterials(material){
 const feathers = new Set(DATA.feathers);
 const plumage = material('水鸟羽毛',`
   vec4 bird=wakes[0];
   float nearest=dot(wp.xz-bird.xy,wp.xz-bird.xy);
   for(int i=1;i<5;i++){
     vec2 d=wp.xz-wakes[i].xy;
     float dist2=dot(d,d);
     if(dist2<nearest){bird=wakes[i];nearest=dist2;}
   }
   vec2 axis=vec2(cos(bird.z),sin(bird.z));
   vec2 rel=wp.xz-bird.xy;
   vec3 local=vec3(dot(rel,axis),dot(rel,vec2(-axis.y,axis.x)),wp.y+.65)/bird.w;
   // 顺着羽干改变细纹走向。视距拉远时按屏幕上的纹理密度滤除亚像素细节。
   float neck=smoothstep(.16,.35,local.x+.64*(local.z-.17));
   vec2 side=vec2(local.x,.8*local.z-.58*abs(local.y));
   vec2 strand=mix(vec2(side.x,side.y+.29*side.x),
                   vec2(local.z,local.y*.86+.38*local.x-.089*local.z),neck);
   float px=max(length(dFdx(local)),length(dFdy(local)));
   float fluff=noise(strand*vec2(77.,212.));
   float cluster=noise(strand*vec2(46.,97.)+vec2(13.7,8.2));
   float fibers=noise(strand*vec2(121.,830.)+vec2(1.5*cluster,fluff*1.8));
   float rough=(1.-smoothstep(.0013,.005,px))*(fibers-.5);
   // 转到侧颊和背部的羽根，让细纹仍沿表面展开。
   float nape=noise((local.yz+local.x*vec2(.61,-.4))*vec2(535.,371.));
   rough+=.57*(nape-.5)*(1.-smoothstep(.001,.005,px));
   rough+=(1.-smoothstep(.004,.016,px))*(.63*(fluff-.5)+.39*(cluster-.5));
   vec3 V=normalize(cameraPosition-wp);
   float facing=clamp(abs(dot(V,N)),0.,1.);
   vec3 R=reflect(-V,N);
   float rim=pow(1.-facing,3.);
   float sky=smoothstep(-.24,.95,R.y);
   float wet=1.-smoothstep(.0,.046,local.z+.007*(cluster-.5));
   float sheen=pow(max(0.,dot(R,normalize(vec3(-.78,1.09,.61)))),11.);
   float down=mix(.87,1.06,smoothstep(.014,.04,albedo.r));
   vec3 silver=mix(vec3(.74,.81,.99),vec3(.51,.68,1.0),night);
   // 羽缘会映出冷天光，弯折部沿太阳方向给一点暖高光，贴水时有更窄的反射带。
   vec3 soft=silver*(.0035+.031*sky+.051*rim)*(.82+.18*N.y);
   float highSky=pow(max(0.,R.y),9.);
   vec3 glint=mix(vec3(1.,.81,.66),vec3(.51,.72,1.),night)*(.071*sheen+.043*highSky);
   vec3 horizon=skyColor(vec3(R.x,.075,R.z));
   soft+=horizon*(.037*rim+.012*sky+.012*wet)*(.38+.62*night);
   soft+=wet*(.035+.086*rim)*silver*sky;
   outgoingLight=(outgoingLight*(1.03-.32*wet)+albedo*mix(.27,.135,night))*(1.+.66*rough)
     +(soft+glint)*mix(1.,.48,night)*down*max(.12,1.+1.15*rough);
 `,'uniform vec4 wakes[5];');
 plumage.flatShading=false;
 plumage.roughness=.56;

 const bill = material('水鸟喙甲',`
   vec3 V=normalize(cameraPosition-wp);
   vec3 R=reflect(-V,N);
   float gloss=pow(max(0.,dot(R,normalize(vec3(-.7,.94,.3)))),48.);
   float edge=pow(1.-clamp(abs(dot(V,N)),0.,1.),3.);
   float tiny=noise((wp.yz+wp.x*.76)*vec2(494.,312.))-.5;
   float curve=smoothstep(-.35,.95,N.y);
   float cloud=pow(max(0.,R.y),8.);
   float varnish=.059*curve+.26*gloss+.15*edge+.41*cloud;
   vec3 shine=vec3(1.,.88,.78)*varnish*smoothstep(-.55,.78,R.y);
   outgoingLight+=shine*smoothstep(.08,.43,albedo.r)*mix(1.,.38,night)*(1.+.26*tiny)
                 +albedo*mix(.23+.47*curve+.049*tiny,.11+.074*curve,night);
 `);
 bill.flatShading=false;
 bill.roughness=.355;

 const eye = material('水鸟虹膜',`
   vec3 V=normalize(cameraPosition-wp);
   vec3 R=reflect(-V,N);
   float spec=pow(max(0.,dot(R,normalize(vec3(-.54,.78,.32)))),35.);
   float lid=smoothstep(.06,.48,R.y);
   vec3 moist=vec3(.62,.78,.99)*(.039*lid+.55*spec);
   outgoingLight+=mix(1.,.37,night)*(moist+albedo*.53);
 `);
 eye.flatShading=false;
 eye.roughness=.19;
 const eyes=new Set(['141419','b1512f','080b12','fff5da']);
 return key=>feathers.has(key)?plumage:eyes.has(key)?eye:bill;
}

/* 导出顶点按毫米量化，唇线等换色边界又会分开顶点。沿面部相邻多边形柔化
   一次顶点法线和肤色，保留鼻梁与轮廓折角，不改变源坐标。 */
const processed=new WeakSet();
function softenFace(renderer,scene,camera,geometry) {
 if(processed.has(geometry))return;
 processed.add(geometry);
 const {position,normal,color}=geometry.attributes;
 const triangles=geometry.index.array;
 const points=[],map=new Map(),index=[];
 const seated=geometry.boundingSphere.center.y+geometry.boundingSphere.radius<1.68;
 for(let i=0;i<position.count;i++){
   const x=position.getX(i),y=position.getY(i),z=position.getZ(i);
   if(y<(seated?1.21:1.48)||Math.abs(x)>.17)continue;
   const r=color.getX(i),g=color.getY(i),b=color.getZ(i);
   if(r<.13||r<1.4*g||r<1.69*b)continue;
   const key=(Math.round(x*1000)*2048+Math.round(y*1000))*2048+Math.round(z*1000);
   let p=map.get(key);
   if(!p){
     p={ids:[],adj:new Set(),v:[0,0,0,0,0,0]};
     points.push(p);map.set(key,p);
   }
   p.ids.push(i);
   index[i]=p;
   for(let k=0;k<3;k++){
     p.v[k]+=normal.array[3*i+k];p.v[k+3]+=color.array[3*i+k];
   }
 }
 for(const p of points)for(let k=0;k<6;k++)p.v[k]/=p.ids.length;
 for(let i=0;i<triangles.length;i+=3){
   const a=index[triangles[i]],b=index[triangles[i+1]],c=index[triangles[i+2]];
   if(!a||!b||!c)continue;
   a.adj.add(b).add(c);b.adj.add(a).add(c);c.adj.add(a).add(b);
 }
 for(const p of points){
   const v=p.v.slice();
   let weight=1.;
   for(const {v:q} of p.adj){
     const dot=p.v[0]*q[0]+p.v[1]*q[1]+p.v[2]*q[2];
     const w=1.5*Math.max(0,dot-.17)/p.adj.size;
     for(let k=0;k<6;k++)v[k]+=w*q[k];
     weight+=w;
   }
   const d=Math.hypot(v[0],v[1],v[2])||1.;
   for(const id of p.ids)for(let k=0;k<3;k++){
     normal.array[id*3+k]=v[k]/d;color.array[id*3+k]=v[k+3]/weight;
   }
 }
 normal.needsUpdate=true;color.needsUpdate=true;
}
/* 人物按原型局部坐标着色，实例旋转后衣纹、肤色颗粒和头发高光仍贴着网格。 */
export function humanMaterial(material) {
 const m=material('人物',`
   vec3 look=normalize(cameraPosition-wp);
   float edge=1.-clamp(dot(N,look),0.,1.);
   vec3 sunDir=normalize(vec3(-.78,.94,.61));
   float side=clamp(dot(look,-sunDir)+.42,0.,1.);
   float wrap=smoothstep(-.64,.22,dot(N,sunDir));
   float fresnel=edge*edge*(.18+.82*edge);
   vec3 scatter=albedo*vec3(.144,.061,.038)*(1.-wrap)*skinAmount;
   vec3 fuzz=vec3(.096,.085,.074)*fresnel*(.3+side)*(.85-.47*skinAmount);
   outgoingLight+=(scatter+fuzz)*(1.-night)+albedo*(.02+night*.058);
   // 柔光从背光处透过皮肤。细发的掠射高光在转动镜头时随视线移动。
   float warmRim=pow(max(0.,dot(look,-sunDir)),3.)*edge;
   float silk=pow(max(0.,dot(N,normalize(look+sunDir))),12.);
   outgoingLight+=skinAmount*(vec3(.185,.064,.042)*warmRim+.021*silk)*(1.-.55*night);
   outgoingLight+=hair*(vec3(.068,.055,.051)*silk+vec3(.046,.051,.067)*fresnel)*(.92-.55*night);
   outgoingLight*=fabricShade;
 `,'varying vec3 humanLocal;',`
   vec3 hp=humanLocal;
   vec2 weave=vec2(hp.x+.68*hp.z,hp.y-.17*hp.z);
   vec3 pigment=diffuseColor.rgb;
   float skinAmount=step(.13,pigment.r)*step(pigment.g*1.4,pigment.r)*step(pigment.b*1.69,pigment.r);
   float hair=(1.-smoothstep(.055,.092,max(pigment.r,pigment.g)))*smoothstep(1.453,1.548,hp.y);
   float pixel=max(length(dFdx(hp)),length(dFdy(hp)));
   float fine=1.-smoothstep(.001,.006,pixel);
   float mid=1.-smoothstep(.006,.023,pixel);
   float fiber=noise(weave*vec2(620.,385.))-.5;
   float soft=noise(weave*vec2(61.,87.))-.5;
   float grain=noise(weave*vec2(110.,317.))-.5;
   float twill=sin(dot(weave,vec2(1020.,1830.))+soft*1.4);
   diffuseColor.rgb*=1.+mid*.067*soft+fine*(.12*fiber+.099*grain+.052*twill*(1.-skinAmount))*(1.-.53*skinAmount);
   diffuseColor.rgb*=1.+skinAmount*vec3(.068,-.015,-.039)*mid*soft;
   // 发流细节、棉布纤维只在像素足够时出现。
   float strands=noise(vec2(hp.x*453.+hp.z*321.+soft*1.6,hp.y*46.))-.5;
   diffuseColor.rgb*=1.+.39*hair*mid*strands;
   float denim=step(pigment.r,pigment.b)*smoothstep(.1,.28,pigment.b);
   diffuseColor.rgb*=1.+fine*denim*(.095*twill+.12*grain);
   // 眼窝和发际处的遮蔽，脸颊有轻微暖色。远景按像素覆盖淡出。
   if(hp.y>1.49&&skinAmount>.5){
     float warm=smoothstep(.71,.80,pigment.r);
     float altitude=hp.y-1.596-mix(-.009,.007,warm);
     float eyes=exp(-pow(abs(altitude-.002)*91.,2.));
     float blush=exp(-pow(abs(altitude+.024)*42.,2.));
     float edgeShade=smoothstep(.039,.071,altitude);
     vec2 offset=hp.xz-vec2(0.,.078);
     float cheek=smoothstep(.035,.071,length(offset));
     float root=exp(-pow((abs(altitude-.052))*48.,2.));
     float jaw=exp(-pow((abs(altitude+.092))*47.,2.));
     diffuseColor.rgb*=1.-.085*root-.09*jaw;
     diffuseColor.rgb*=1.+mid*cheek*(blush*vec3(.058,-.036,-.053)-eyes*vec3(.19,.23,.195)-edgeShade*.21);
   }
   // 接触暗部只落在躯干、领口、背带内沿和鞋底附近。
   float body=1.-smoothstep(.145,.19,abs(hp.x));
   float underChin=exp(-pow(abs(hp.y-1.49)*22.,2.))*body;
   float strap=exp(-pow(abs(abs(hp.x)-.126)*39.,2.))*step(.05,hp.z)*smoothstep(1.1,1.32,hp.y)*(1.-smoothstep(1.405,1.472,hp.y));
   float fabricShade=1.-.25*underChin-.14*strap-.245*(1.-smoothstep(.035,.105,hp.y));
 `);
 const compile=m.onBeforeCompile;
 m.onBeforeCompile=shader=>{
   compile(shader);
   shader.vertexShader='varying vec3 humanLocal;\n'+shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n humanLocal=position;');
 };
 m.flatShading=false;
 m.roughness=.72;
 m.onBeforeRender=softenFace;
 return m;
}
